"""Follow-up analyses defined in reports/followups_plan.md (committed before this script existed).

Part A (registered items, development data 2008-2020): weekly robustness, best event-level edge
in the null, sizing decision, missing metrics and the 10 bps level.
Part B (post-decision, holdout 2021-2026, descriptive only): missing metrics and 10 bps on the
holdout, the sizing effect, and walk-forward selection continuing through the holdout.

Run from the project root:  .venv/bin/python scripts/run_followups.py
Part B re-reads holdout data after the decision; it does not write an access record.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from mastudy.backtest import execution_returns, strategy_returns
from mastudy.events import best_event_edge, forward_returns
from mastudy.grid import Variant, evaluate_grid, grid_positions, make_grid
from mastudy.holdout import holdout_slice
from mastudy.metrics import calmar, holding_period, summarize, turnover
from mastudy.nulls import bootstrap_panel
from mastudy.signals import crossover_state, moving_average, positions
from mastudy.sizing import vol_scale
from mastudy.study import load_development_panel, load_full_panel
from mastudy.walkforward import ensemble_position, walk_forward
from mastudy.weekly import weekly_states, weekly_variant

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "reports" / "followups"
OUT.mkdir(parents=True, exist_ok=True)
SEED, COST, N_NULL, CHUNK, MIN_EVENTS = 20261202, 5, 1000, 50, 5
HORIZONS = (5, 20, 60)
V = make_grid()
FIXED = V.index(Variant("SMA", 50, 200))
ALL = list(range(len(V)))


def f3(x, d=3):
    return None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), d)


def metrics(ret, bh, rf, pos, sl, ret10=None):
    s, b = summarize(ret[sl], rf[sl]), summarize(bh[sl], rf[sl])
    out = dict(sharpe_diff=f3(s["sharpe"] - b["sharpe"]), cagr=f3(s["cagr"], 4), maxdd=f3(s["maxdd"], 4),
               calmar=f3(calmar(ret[sl])), dd_reduction=f3(1 - s["maxdd"] / b["maxdd"]),
               cagr_shortfall=f3(b["cagr"] - s["cagr"], 4))
    if pos is not None:
        out.update(turnover=f3(turnover(pos[sl]), 2), holding_days=f3(holding_period(pos[sl]), 1))
    if ret10 is not None:
        s10 = summarize(ret10[sl], rf[sl])
        out.update(sharpe_diff_10bps=f3(s10["sharpe"] - b["sharpe"]), cagr_10bps=f3(s10["cagr"], 4))
    return out


def bh_metrics(r, rf, sl):
    s = summarize(r[sl], rf[sl])
    return dict(cagr=f3(s["cagr"], 4), maxdd=f3(s["maxdd"], 4), calmar=f3(calmar(r[sl])), sharpe=f3(s["sharpe"]))


def candidates(close, open_, dates, s0, weekly=False):
    pos = (positions(weekly_states(close, dates, [weekly_variant(v) for v in V], s0)) if weekly
           else grid_positions(close, V, s0)).astype(float)
    return pos, {"Fixed SMA 50/200": pos[FIXED], "Ensemble": ensemble_position(pos, ALL)}


def part_a(rng):
    P = load_development_panel(RAW)
    SC = slice(P.s0 + 2, None)
    R = dict(weekly={}, sizing={}, metrics={}, event_null={})
    vt_better = []
    sizing_rows = {}
    weekly_share = {}
    for a, name in enumerate(P.assets):
        r = execution_returns(P.close[a], P.open[a])
        # --- weekly robustness
        dpos, dc = candidates(P.close[a], P.open[a], P.dates, P.s0)
        wpos, wc = candidates(P.close[a], P.open[a], P.dates, P.s0, weekly=True)
        R["weekly"][name] = {}
        for k in dc:
            R["weekly"][name][k] = dict(daily=metrics(strategy_returns(dc[k], r, P.rf, COST), r, P.rf, dc[k], SC),
                                        weekly=metrics(strategy_returns(wc[k], r, P.rf, COST), r, P.rf, wc[k], SC))
        bsh = summarize(r[SC], P.rf[SC])["sharpe"]
        wsd = [summarize(strategy_returns(wpos[j], r, P.rf, COST)[SC], P.rf[SC])["sharpe"] - bsh for j in ALL]
        dsd = [summarize(strategy_returns(dpos[j], r, P.rf, COST)[SC], P.rf[SC])["sharpe"] - bsh for j in ALL]
        weekly_share[name] = dict(weekly=int(np.sum(np.array(wsd) > 0)), daily=int(np.sum(np.array(dsd) > 0)))
        # --- sizing and metrics (incl. 10 bps)
        w = positions(vol_scale(P.close[a]))
        R["metrics"][name] = {"Buy and hold": bh_metrics(r, P.rf, SC)}
        sizing_rows[name] = {}
        for k, p in dc.items():
            ret = strategy_returns(p, r, P.rf, COST)
            R["metrics"][name][k] = metrics(ret, r, P.rf, p, SC, strategy_returns(p, r, P.rf, 10))
            pv = p * w
            vt = metrics(strategy_returns(pv, r, P.rf, COST), r, P.rf, pv, SC)
            sizing_rows[name][k] = dict(fixed=R["metrics"][name][k], vol_target=vt)
            vt_better.append((vt["sharpe_diff"], R["metrics"][name][k]["sharpe_diff"]))
    R["weekly_share_of_26_beating_bh"] = weekly_share
    vt_mean = float(np.mean([x for x, _ in vt_better]))
    ff_mean = float(np.mean([y for _, y in vt_better]))
    R["sizing"] = dict(per_asset=sizing_rows, mean_sharpe_diff_fixed=f3(ff_mean), mean_sharpe_diff_vol_target=f3(vt_mean),
                       decision="Volatility targeting" if vt_mean > ff_mean else "Fixed fraction")

    # --- best event-level edge under the registered bootstrap null
    A, T = P.close.shape
    r_pool = P.close[:, 1:] / P.close[:, :-1] - 1
    gap_pool = P.open[:, 1:] / P.close[:, :-1] - 1

    def best_edges(close, opens):
        """close, opens: (A, T) -> {h: best edge across 130 variants}"""
        out = {h: -np.inf for h in HORIZONS}
        for a in range(A):
            m = {}
            ent = []
            for v in V:
                for wnd in (v.short, v.long):
                    m.setdefault((v.kind, wnd), moving_average(close[a], v.kind, wnd))
                st = crossover_state(m[(v.kind, v.short)], m[(v.kind, v.long)], P.s0)
                e = np.zeros(T, bool)
                e[1:] = (st[1:] == 1) & (st[:-1] == 0)
                ent.append(e)
            ent = np.array(ent)
            for h in HORIZONS:
                f = forward_returns(opens[a], h)
                be = best_event_edge(f, ent, P.s0, T - 1 - h, MIN_EVENTS)
                if np.isfinite(be):
                    out[h] = max(out[h], be)
        return out

    real = best_edges(P.close, P.open)
    sims = {h: [] for h in HORIZONS}
    for c0 in range(0, N_NULL, CHUNK):
        close, opens, _ = bootstrap_panel(r_pool, gap_pool, P.rf[1:], T, CHUNK, 10, P.close[:, 0], rng)
        for i in range(CHUNK):
            b = best_edges(close[i], opens[i])
            for h in HORIZONS:
                sims[h].append(b[h])
    R["event_null"] = {h: dict(real_best=f3(real[h], 5), null_p95=f3(np.percentile(sims[h], 95), 5),
                               null_median=f3(np.median(sims[h]), 5), pct_rank=f3(np.mean(np.array(sims[h]) < real[h])))
                       for h in HORIZONS}
    return R


def part_b(sizing_decision):
    P = load_full_panel(RAW, opening_holdout=True)      # verification-style re-read after the decision
    HS = holdout_slice(P.dates, "2021-01-01")
    R = dict(window=f"{P.dates[HS.start - 1].date()} open to {P.dates[-1].date()}", metrics={}, sizing={}, walk_forward={})
    for a, name in enumerate(P.assets):
        r = execution_returns(P.close[a], P.open[a])
        _, dc = candidates(P.close[a], P.open[a], P.dates, P.s0)
        w = positions(vol_scale(P.close[a]))
        R["metrics"][name] = {"Buy and hold": bh_metrics(r, P.rf, HS)}
        R["sizing"][name] = {}
        for k, p in dc.items():
            R["metrics"][name][k] = metrics(strategy_returns(p, r, P.rf, COST), r, P.rf, p, HS, strategy_returns(p, r, P.rf, 10))
            pv = p * w
            R["sizing"][name][k] = metrics(strategy_returns(pv, r, P.rf, COST), r, P.rf, pv, HS)
        pos = grid_positions(P.close[a], V, P.s0)
        wf = walk_forward(pos, r, P.rf, P.dates, P.s0 + 2, 5, cost_bps=COST)
        R["walk_forward"][name] = dict(
            holdout=metrics(wf.returns, r, P.rf, wf.pos, HS),
            picks=[dict(year=s.test_year, pick=V[s.variant].label, train=f3(s.train_stat), test=f3(s.test_stat))
                   for s in wf.selections if s.test_year >= 2021])
    R["sizing_decision_used"] = sizing_decision
    return R


def pct(x):
    return "–" if x is None else f"{x:.1%}"


def sgn(x):
    return "–" if x is None else f"{x:+.2f}"


def write_report(A, B):
    L = ["# Follow-up analyses", "",
         "Closes the gaps listed in `VERIFICATION.md` §8.1, using the definitions in [followups_plan.md](followups_plan.md), "
         "which were written before this code existed. **None of this changes the registered decision** "
         "(0 of 10 approved, do not trade).", "",
         "- **Part A, registered items on development data (2008-06-25 to 2020-12-31).**",
         f"- **Part B, post-decision on holdout data ({B['window']}), descriptive only.** Uses the corrected window "
         "(intervals wholly inside the holdout).", "", "---", "", "## Part A. Registered items, development data", "",
         "### A1. Weekly-frequency robustness", "",
         "Decisions at each week's last close, windows converted to weeks (50/200 days → 10/40 weeks).", "",
         "| Asset | Candidate | Sharpe vs B&H: daily → weekly | Drawdown reduction: daily → weekly | CAGR shortfall: daily → weekly | Turnover per year: daily → weekly |",
         "|---|---|---|---|---|---|"]
    for a, d in A["weekly"].items():
        for k, x in d.items():
            dd, ww = x["daily"], x["weekly"]
            L.append(f"| {a} | {k} | {sgn(dd['sharpe_diff'])} → {sgn(ww['sharpe_diff'])} | {pct(dd['dd_reduction'])} → {pct(ww['dd_reduction'])} | "
                     f"{pct(dd['cagr_shortfall'])} → {pct(ww['cagr_shortfall'])} | {dd['turnover']} → {ww['turnover']} |")
    ws = A["weekly_share_of_26_beating_bh"]
    L += ["", "Variants beating buy and hold on Sharpe, of 26 per asset (daily → weekly): " +
          "; ".join(f"{a} {v['daily']} → {v['weekly']}" for a, v in ws.items()) +
          f". Total: {sum(v['daily'] for v in ws.values())} → {sum(v['weekly'] for v in ws.values())} of 130.", "",
          "### A2. Best event-level edge under the null", "",
          f"Largest excess forward return after crossovers across 130 variants (each with ≥ {MIN_EVENTS} events), against "
          f"{N_NULL} block-bootstrap histories.", "",
          "| Horizon | Real best edge | Null median | Null 95th percentile | Real percentile |", "|---|---|---|---|---|"]
    for h, x in A["event_null"].items():
        L.append(f"| {h} days | {x['real_best']:+.2%} | {x['null_median']:+.2%} | {x['null_p95']:+.2%} | {x['pct_rank']:.0%} |")
    s = A["sizing"]
    L += ["", "### A3. Sizing decision", "",
          f"Average Sharpe difference vs buy and hold across the 10 combinations, 2008–2020: fixed fraction "
          f"**{s['mean_sharpe_diff_fixed']:+.3f}**, volatility targeting **{s['mean_sharpe_diff_vol_target']:+.3f}**. "
          f"Decision under the rule fixed in the plan: **{s['decision']}**.", "",
          "| Asset | Candidate | Sharpe vs B&H: fixed / vol-targeted | Max drawdown: fixed / vol-targeted | CAGR: fixed / vol-targeted |",
          "|---|---|---|---|---|"]
    for a, d in s["per_asset"].items():
        for k, x in d.items():
            L.append(f"| {a} | {k} | {sgn(x['fixed']['sharpe_diff'])} / {sgn(x['vol_target']['sharpe_diff'])} | "
                     f"{pct(x['fixed']['maxdd'])} / {pct(x['vol_target']['maxdd'])} | {pct(x['fixed']['cagr'])} / {pct(x['vol_target']['cagr'])} |")
    L += ["", "### A4. Missing metrics and 10 bps, development period", ""]
    L += metric_table(A["metrics"])
    L += ["", "---", "", "## Part B. Post-decision, holdout data (descriptive only)", "", "### B1. Missing metrics and 10 bps, holdout", ""]
    L += metric_table(B["metrics"])
    L += ["", f"### B2. Sizing in the holdout", "",
          f"Sizing chosen in A3: **{B['sizing_decision_used']}**. The registered holdout results already use fixed fraction. "
          "Volatility-targeted figures for comparison:", "",
          "| Asset | Candidate | Sharpe vs B&H | Max drawdown | Drawdown reduction | CAGR |", "|---|---|---|---|---|---|"]
    for a, d in B["sizing"].items():
        for k, x in d.items():
            L.append(f"| {a} | {k} | {sgn(x['sharpe_diff'])} | {pct(x['maxdd'])} | {pct(x['dd_reduction'])} | {pct(x['cagr'])} |")
    L += ["", "### B3. Walk-forward selection through the holdout (research, RQ5)", "",
          "| Asset | Picks 2021–2026 | Sharpe vs B&H | CAGR (B&H) | Max drawdown | Drawdown reduction |", "|---|---|---|---|---|---|"]
    for a, x in B["walk_forward"].items():
        picks = ", ".join(f"{p['year']}: {p['pick']}" for p in x["picks"])
        m, bh = x["holdout"], B["metrics"][a]["Buy and hold"]
        L.append(f"| {a} | {picks} | {sgn(m['sharpe_diff'])} | {pct(m['cagr'])} ({pct(bh['cagr'])}) | {pct(m['maxdd'])} | {pct(m['dd_reduction'])} |")
    (ROOT / "reports" / "followups_results.md").write_text("\n".join(L) + "\n")


def metric_table(M):
    L = ["| Asset | Plan | CAGR | Max drawdown | Calmar | Sharpe vs B&H (5 bps → 10 bps) | Turnover per year | Average holding (days) |",
         "|---|---|---|---|---|---|---|---|"]
    for a, d in M.items():
        for k, x in d.items():
            if k == "Buy and hold":
                L.append(f"| {a} | Buy and hold | {pct(x['cagr'])} | {pct(x['maxdd'])} | {x['calmar']} | – | 0 | whole period |")
            else:
                L.append(f"| {a} | {k} | {pct(x['cagr'])} | {pct(x['maxdd'])} | {x['calmar']} | {sgn(x['sharpe_diff'])} → "
                         f"{sgn(x['sharpe_diff_10bps'])} | {x['turnover']} | {x['holding_days']} |")
    return L


def main():
    rng = np.random.default_rng(SEED)
    A = part_a(rng)
    B = part_b(A["sizing"]["decision"])
    (OUT / "results.json").write_text(json.dumps(dict(part_a_registered_development=A, part_b_post_decision_holdout=B),
                                                 indent=1, default=str))
    write_report(A, B)
    print("Done. Sizing decision:", A["sizing"]["decision"])
    print("Event null:", A["event_null"])


if __name__ == "__main__":
    main()
