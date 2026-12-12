"""Stage 5: the one-time holdout evaluation of the registered candidates.

    .venv/bin/python scripts/run_holdout.py --dry-run   # rehearsal on 2018-2020 development data
    .venv/bin/python scripts/run_holdout.py --open      # the real, one-time run
    .venv/bin/python scripts/run_holdout.py --verify    # afterwards: recompute and compare, writes nothing

The real run first checks that the registered documents and data snapshot are unchanged and the
code is committed, then records the access time in reports/holdout/ACCESS.json before loading any
holdout data. A second real run is refused.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from mastudy.backtest import execution_returns, strategy_returns
from mastudy.grid import Variant, grid_positions, make_grid
from mastudy.holdout import (criterion_1, criterion_3, criterion_4, direction_ok, matched_random_paths,
                             record_access)
from mastudy.metrics import summarize
from mastudy.power import sharpe_diff_interval
from mastudy.regimes import REGIMES, regime_labels
from mastudy.signals import positions
from mastudy.sizing import vol_scale
from mastudy.study import load_development_panel, load_full_panel
from mastudy.walkforward import ensemble_position

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SEED = 20261201
COST = 5
N_BOOT, BLOCK = 2000, 20
N_RANDOM = 2000
N_COMBOS = 10
LOWER_Q = 0.10 / 2 / N_COMBOS               # 0.005: Bonferroni-adjusted 90% interval
RANDOM_THRESHOLD = 1 - 0.05 / N_COMBOS      # 0.995

V = make_grid()
FIXED = V.index(Variant("SMA", 50, 200))
NEIGHBOURS = [V.index(Variant("SMA", 20, 200)), V.index(Variant("SMA", 50, 100)), V.index(Variant("EMA", 50, 200))]
SMA_IDX = [j for j, v in enumerate(V) if v.kind == "SMA"]
EMA_IDX = [j for j, v in enumerate(V) if v.kind == "EMA"]
ALL_IDX = list(range(len(V)))


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def preflight() -> str:
    """Integrity checks before the real run. Returns the commit hash being run."""
    reg = ROOT / "registration" / "2026-11-30"
    for line in (reg / "SHA256SUMS").read_text().splitlines():
        h, name = line.split()
        assert sha256(reg / name) == h, f"registered copy changed: {name}"
        assert (ROOT / name).read_bytes() == (reg / name).read_bytes(), f"working copy differs from registered: {name}"
    for line in (RAW / "SHA256SUMS").read_text().splitlines():
        h, name = line.split()
        assert sha256(RAW / name) == h, f"data changed: {name}"
    status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
    assert status.strip() == "", "commit all code before the real run"
    subprocess.run(["git", "merge-base", "--is-ancestor", "pre-holdout", "HEAD"], cwd=ROOT, check=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def max_dd(ret):
    eq = np.cumprod(1 + ret, axis=-1)
    return (eq / np.maximum.accumulate(eq, axis=-1) - 1).min(-1)


def window_stats(ret, bh, rf):
    s, b = summarize(ret, rf), summarize(bh, rf)
    return dict(sharpe=float(s["sharpe"]), bh_sharpe=float(b["sharpe"]), sharpe_diff=float(s["sharpe"] - b["sharpe"]),
                cagr=float(s["cagr"]), bh_cagr=float(b["cagr"]), maxdd=float(s["maxdd"]), bh_maxdd=float(b["maxdd"]),
                dd_reduction=float(1 - s["maxdd"] / b["maxdd"]), cagr_shortfall=float(b["cagr"] - s["cagr"]))


def random_returns(paths, prev_pos, r, rf):
    """Returns of random position paths over the window, charging costs from the real prior position."""
    dp = np.abs(np.diff(paths, axis=1, prepend=np.full((len(paths), 1), prev_pos)))
    return paths * r + (1 - paths) * rf - COST / 1e4 * dp


def evaluate(P, h0: int, rng, scaled: bool = False) -> dict:
    """scaled=True applies volatility-targeted sizing (reports/followups_plan.md section 4); the registered run used False."""
    A, T = P.close.shape
    # NOTE (found during verification): with h0 = last 2020 trading day, the first interval counted here runs from
    # the open on 2020-12-31 to the open on 2021-01-04, so one 2020 session is included. Kept as run;
    # scripts/holdout_boundary_check.py shows no criterion outcome changes when it is excluded.
    H = slice(h0 + 1, None)
    FULL = slice(P.s0 + 2, None)
    out = {}
    for a in range(A):
        name = P.assets[a]
        r = execution_returns(P.close[a], P.open[a])
        pos = grid_positions(P.close[a], V, P.s0).astype(float)
        labels = regime_labels(P.close[a])
        lab_hold = np.r_[-1, labels[:-1]]
        rf = P.rf
        w = positions(vol_scale(P.close[a])) if scaled else np.ones(T)

        def ret_of(p):
            return strategy_returns(p, r, rf, COST)

        cands = {"Fixed SMA 50/200": (pos[FIXED] * w, [pos[j] * w for j in NEIGHBOURS], [ALL_IDX[FIXED]]),
                 "Ensemble": (ensemble_position(pos, ALL_IDX) * w,
                              [ensemble_position(pos, SMA_IDX) * w, ensemble_position(pos, EMA_IDX) * w], ALL_IDX)}
        out[name] = {}
        for cname, (p, comparisons, members) in cands.items():
            ret = ret_of(p)
            st = window_stats(ret[H], r[H], rf[H])
            point, lower = sharpe_diff_interval(ret[H], r[H], rf[H], rng, LOWER_Q, N_BOOT, BLOCK)
            _, lower90 = sharpe_diff_interval(ret[H], r[H], rf[H], rng, 0.05, N_BOOT, BLOCK)
            # matched random benchmark: each member's trades moved to random dates, then averaged
            acc = np.zeros((N_RANDOM, len(r[H])))
            for j in members:
                acc += matched_random_paths(pos[j][H].astype(int), rng, N_RANDOM)
            paths = acc / len(members) * w[H]
            rr = random_returns(paths, p[h0], r[H], rf[H])
            rand_dd_red = 1 - max_dd(rr) / st["bh_maxdd"]
            random_pct = float((rand_dd_red < st["dd_reduction"]).mean())
            c1 = criterion_1(lower, st["dd_reduction"], st["cagr_shortfall"], random_pct, RANDOM_THRESHOLD)
            comp = [window_stats(ret_of(q)[H], r[H], rf[H]) for q in comparisons]
            comp_ok = [direction_ok(c["sharpe_diff"], c["dd_reduction"]) for c in comp]
            c2 = (sum(comp_ok) >= 2) if cname.startswith("Fixed") else all(comp_ok)
            days, short = {}, {}
            for k, rname in enumerate(REGIMES):
                d = np.where(lab_hold[H] == k)[0]
                days[rname] = int(len(d))
                short[rname] = float(np.mean(ret[H][d] - r[H][d]) * 252) if len(d) else float("nan")
            c3 = criterion_3(days, short)
            full_dd = float(summarize(ret[FULL], rf[FULL])["maxdd"])
            c4 = criterion_4(full_dd)
            out[name][cname] = dict(
                **st, ci_point=point, ci_lower_bonferroni=lower, ci_lower_unadjusted=lower90,
                random_dd_reduction_median=float(np.median(rand_dd_red)), random_pct=random_pct,
                c1=c1, c2=dict(passed=bool(c2), comparisons=[dict(sharpe_diff=c["sharpe_diff"], dd_reduction=c["dd_reduction"], ok=o)
                                                         for c, o in zip(comp, comp_ok)]),
                c3=dict(c3, days=days, shortfall=short), c4=dict(passed=c4, full_sample_maxdd=full_dd),
                passed=bool(c1["passed"] and c2 and c3["passed"] and c4),
                invested=float(np.mean(p[H])), entries=int((np.diff(p[H]) > 0).sum()),
                _curve=np.cumprod(1 + ret[H]), _bh=np.cumprod(1 + r[H]))
    return out


def report(res, P, h0, path_md: Path, fig_path: Path, header: list[str]):
    L = header + ["## Decision", "", "| Asset | Candidate | 1 Edge or protection | 2 Stability | 3 Regimes | 4 Loss tolerance | **Approved** |",
                  "|---|---|---|---|---|---|---|"]
    yn = lambda b: "pass" if b else "fail"
    for a, d in res.items():
        for c, x in d.items():
            route = "a" if x["c1"]["a"] else ("b" if x["c1"]["b"] else "")
            L.append(f"| {a} | {c} | {yn(x['c1']['passed'])}{f' ({route})' if route else ''} | {yn(x['c2']['passed'])} | "
                     f"{yn(x['c3']['passed'])} | {yn(x['c4']['passed'])} | **{'yes' if x['passed'] else 'no'}** |")
    n_pass = sum(x["passed"] for d in res.values() for x in d.values())
    L += ["", f"**{n_pass} of {N_COMBOS}** combinations meet all four criteria." +
          (" The registered decision is **do not trade**." if n_pass == 0 else ""), "",
          "## Performance in the holdout window", "",
          "| Asset | Candidate | Sharpe (B&H) | Sharpe vs B&H | Bonferroni lower bound | CAGR (B&H) | Max drawdown (B&H) | Drawdown reduction | Random-timing percentile | Avg invested | Entries |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, d in res.items():
        for c, x in d.items():
            L.append(f"| {a} | {c} | {x['sharpe']:.2f} ({x['bh_sharpe']:.2f}) | {x['sharpe_diff']:+.2f} | {x['ci_lower_bonferroni']:+.2f} | "
                     f"{x['cagr']:.1%} ({x['bh_cagr']:.1%}) | {x['maxdd']:.1%} ({x['bh_maxdd']:.1%}) | {x['dd_reduction']:.0%} | "
                     f"{x['random_pct']:.1%} | {x['invested']:.0%} | {x['entries']} |")
    L += ["", "Thresholds: Bonferroni lower bound above 0 for 1(a); for 1(b), drawdown reduction ≥ 30%, CAGR shortfall ≤ 2 points, "
          "random-timing percentile above 99.5%.", "", "## Regimes in the holdout window", "",
          "Annualised return of the candidate minus buy and hold, by regime (days in brackets). Criterion 3 applies to regimes with ≥ 250 days.", "",
          "| Asset | Candidate | " + " | ".join(REGIMES) + " |", "|---|---|" + "---|" * len(REGIMES)]
    for a, d in res.items():
        for c, x in d.items():
            cells = [f"{x['c3']['shortfall'][k]:+.1%} ({x['c3']['days'][k]})" if x['c3']['days'][k] else "–" for k in REGIMES]
            L.append(f"| {a} | {c} | " + " | ".join(cells) + " |")
    L += ["", "## Stability comparisons (criterion 2)", "",
          "Fixed SMA 50/200 needs ≥ 2 of SMA 20/200, SMA 50/100, EMA 50/200; the ensemble needs both its SMA and EMA halves. "
          "'In direction' means Sharpe vs B&H above 0 or drawdown reduction ≥ 30%.", "",
          "| Asset | Candidate | Comparison rules: Sharpe vs B&H / drawdown reduction |", "|---|---|---|"]
    for a, d in res.items():
        for c, x in d.items():
            L.append(f"| {a} | {c} | " + "; ".join(f"{k['sharpe_diff']:+.2f} / {k['dd_reduction']:.0%} {'✓' if k['ok'] else '✗'}"
                                                   for k in x["c2"]["comparisons"]) + " |")
    L += ["", "## Full-sample drawdown (criterion 4)", "", "| Asset | Candidate | Max drawdown, scoring start to end |", "|---|---|---|"]
    for a, d in res.items():
        for c, x in d.items():
            L.append(f"| {a} | {c} | {x['c4']['full_sample_maxdd']:.1%} |")
    fig, axes = plt.subplots(1, len(res), figsize=(15, 3.2))
    d0 = P.dates[h0 + 1:]
    for ax, (a, d) in zip(axes, res.items()):
        ax.plot(d0, d["Fixed SMA 50/200"]["_bh"], color="#8b94a3", ls="--", lw=1.3, label="Buy and hold")
        ax.plot(d0, d["Fixed SMA 50/200"]["_curve"], color="#257de0", lw=1.4, label="Fixed SMA 50/200")
        ax.plot(d0, d["Ensemble"]["_curve"], color="#f47230", lw=1.4, label="Ensemble")
        ax.set_title(a); ax.grid(alpha=0.25)
    axes[0].legend(frameon=False, fontsize=7)
    fig.tight_layout(); fig.savefig(fig_path, dpi=120); plt.close(fig)
    L += ["", f"![Growth of $1 in the holdout window]({fig_path.name if fig_path.parent == path_md.parent else 'holdout/' + fig_path.name})", ""]
    path_md.write_text("\n".join(L))
    return n_pass


def strip(res):
    return {a: {c: {k: v for k, v in x.items() if not k.startswith("_")} for c, x in d.items()} for a, d in res.items()}


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true", help="rehearse on 2018-2020 development data")
    g.add_argument("--open", action="store_true", help="the one-time real holdout run")
    g.add_argument("--verify", action="store_true",
                   help="after the real run: recompute and compare with the stored results (no new access record, no files written)")
    args = ap.parse_args()
    rng = np.random.default_rng(SEED)

    if args.dry_run:
        P = load_development_panel(RAW)
        h0 = int(np.searchsorted(P.dates, pd.Timestamp("2018-01-01"))) - 1
        out_dir = ROOT / "reports" / "holdout_dry_run"
        out_dir.mkdir(parents=True, exist_ok=True)
        header = ["# Stage 5 DRY RUN (not the holdout)", "",
                  "Rehearsal of the stage-5 pipeline on development data, treating 2018-2020 as a stand-in holdout. "
                  "These numbers are not study results.", ""]
        res = evaluate(P, h0, rng)
        n = report(res, P, h0, out_dir / "results.md", out_dir / "growth.png", header)
        (out_dir / "results.json").write_text(json.dumps(strip(res), indent=1, default=float))
        print(f"Dry run complete: {n} of {N_COMBOS} pass on the stand-in window. Output in {out_dir}")
        return

    if args.verify:
        stored_path = ROOT / "reports" / "holdout" / "results.json"
        assert (ROOT / "reports" / "holdout" / "ACCESS.json").exists(), "nothing to verify: the holdout has not been run"
        P = load_full_panel(RAW, opening_holdout=True)
        h0 = int(np.searchsorted(P.dates, pd.Timestamp("2021-01-01"))) - 1
        fresh = json.loads(json.dumps(strip(evaluate(P, h0, rng)), default=float))
        stored = json.loads(stored_path.read_text())
        diffs = []

        def cmp(a, b, path=""):
            if isinstance(a, dict):
                for k in set(a) | set(b):
                    cmp(a.get(k), b.get(k), f"{path}/{k}")
            elif isinstance(a, list) or isinstance(b, list):
                if not (isinstance(a, list) and isinstance(b, list)) or len(a) != len(b):
                    diffs.append((path, f"list length {len(a) if isinstance(a, list) else a}",
                                  f"list length {len(b) if isinstance(b, list) else b}"))
                    return
                for i, (x, y) in enumerate(zip(a, b)):
                    cmp(x, y, f"{path}[{i}]")
            elif isinstance(a, float) and isinstance(b, float):
                if not (np.isclose(a, b, rtol=1e-12, atol=1e-12) or (np.isnan(a) and np.isnan(b))):
                    diffs.append((path, a, b))
            elif a != b:
                diffs.append((path, a, b))

        cmp(fresh, stored)
        print("VERIFIED: recomputed holdout results identical to stored results" if not diffs
              else f"MISMATCH in {len(diffs)} values, first: {diffs[:3]}")
        return

    commit = preflight()
    rec = record_access(ROOT / "reports" / "holdout" / "ACCESS.json", f"stage 5 real run at commit {commit}")
    print("Holdout access recorded:", rec)
    P = load_full_panel(RAW, opening_holdout=True)
    h0 = int(np.searchsorted(P.dates, pd.Timestamp("2021-01-01"))) - 1
    out_dir = ROOT / "reports" / "holdout"
    header = ["# Stage 5: holdout results", "",
              "| | |", "|---|---|",
              f"| Holdout window | {P.dates[h0 + 1].date()} to {P.dates[-1].date()} ({len(P.dates) - h0 - 1} trading days) |",
              f"| Opened | {rec['opened_at']} (recorded in `reports/holdout/ACCESS.json` before loading) |",
              f"| Code | commit `{commit[:10]}` |",
              "| Settings | Registered: next-open fills, 5 bps per side, T-bills while flat; positions continue from the development history |",
              f"| Multiple testing | Bonferroni for {N_COMBOS} combinations: interval lower bound at the {LOWER_Q:.1%} quantile; random-timing threshold {RANDOM_THRESHOLD:.1%} |",
              ""]
    res = evaluate(P, h0, rng)
    n = report(res, P, h0, ROOT / "reports" / "holdout_results.md", out_dir / "growth.png", header)
    (out_dir / "results.json").write_text(json.dumps(strip(res), indent=1, default=float))
    print(f"Holdout complete: {n} of {N_COMBOS} combinations approved. See reports/holdout_results.md")


if __name__ == "__main__":
    main()
