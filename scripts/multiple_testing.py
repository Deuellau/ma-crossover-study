"""Breadth, Deflated Sharpe, Romano-Wolf, Reality Check / SPA and purged PBO for all MA pairs plus
the monthly 200-day and daily 250-day rules. Exploratory: not pre-registered, run after the holdout.

Strategies per fund (28): the 13 SMA and 13 EMA crossover pairs, a monthly 200-day SMA rule and a
daily 250-day SMA rule, all taking their natural position from the start. Next-open fills, 5 bps,
T-bill interest while in cash. Main evidence: development 2008-2020 and the S&P 500 1960-2005.
The holdout (2021-2026) is reported for the pooled rules only, as description.

Run from the project root:  .venv/bin/python scripts/multiple_testing.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from mastudy.backtest import execution_returns, strategy_returns
from mastudy.data import load_series
from mastudy.grid import make_grid
from mastudy.holdout import holdout_slice, matched_random_paths
from mastudy.metrics import max_drawdown
from mastudy.multitest import (bootstrap_sharpe_diffs, deflated_sharpe, expected_max_sharpe,
                               reality_check_and_spa, romano_wolf, sharpe_diffs)
from mastudy.pbo import pbo
from mastudy.power import sharpe_diff_interval
from mastudy.rules import crossover_state_natural, monthly_price_vs_ma_state, price_vs_ma_state
from mastudy.signals import positions
from mastudy.study import load_full_panel

ROOT = Path(__file__).resolve().parents[1]
SEED, COST, N_BOOT, BLOCK, N_RANDOM = 20261204, 5, 1000, 20, 500
NAMED = ["Monthly SMA 200", "Daily SMA 250", "SMA 50/200", "SMA 20/200", "SMA 50/100"]
GRID = make_grid()
NAMES = [v.label for v in GRID] + ["Monthly SMA 200", "Daily SMA 250"]


def rule_positions(close, dates, start):
    sts = [crossover_state_natural(close, v.short, v.long, start, v.kind) for v in GRID]
    sts += [monthly_price_vs_ma_state(close, dates, 200, start), price_vs_ma_state(close, 250, start)]
    return np.array([positions(s) for s in sts]).astype(float)          # (28, T)


def per_period_ir(active):
    sd = active.std(-1, ddof=1)
    return np.where(sd > 1e-12, active.mean(-1) / np.where(sd > 1e-12, sd, 1), 0.0)


def dsr_block(strat, bench, sl, n_trials):
    """Deflated Sharpe of each strategy's active return (strategy minus buy and hold)."""
    active = strat[:, sl] - bench[:, sl]
    ir = per_period_ir(active)
    sr0 = expected_max_sharpe(float(np.var(ir, ddof=1)), n_trials)
    return [deflated_sharpe(a, sr0) for a in active], sr0


def multi_block(strat, bench, rf, sl, rng):
    obs = sharpe_diffs(strat[:, sl], bench[:, sl], rf[sl])
    boot = bootstrap_sharpe_diffs(strat[:, sl], bench[:, sl], rf[sl], rng, N_BOOT, BLOCK)
    return obs, romano_wolf(obs, boot), reality_check_and_spa(obs, boot, sl.stop - sl.start if sl.stop else None)


def pooled(Rs, rs, rf, pos, sl, rng):
    """Equal-weight across funds. Rs: (A, K, T) rule returns; rs: (A, T); pos: (A, K, T)."""
    strat = Rs.mean(0)                     # (K, T)
    bench = rs.mean(0)                     # (T,)
    out = []
    for k in range(strat.shape[0]):
        point, lo = sharpe_diff_interval(strat[k, sl], bench[sl], rf[sl], rng, 0.05, 2000, BLOCK)
        dd_bh = max_drawdown(bench[sl])
        dd_red = 1 - max_drawdown(strat[k, sl]) / dd_bh
        rand = np.zeros((N_RANDOM, sl.stop - sl.start if sl.stop else len(bench) - sl.start))
        for a in range(rs.shape[0]):
            p = pos[a, k, sl].astype(int)
            paths = matched_random_paths(p, rng, N_RANDOM)
            prev = pos[a, k, sl.start - 1]
            dp = np.abs(np.diff(paths, axis=1, prepend=np.full((N_RANDOM, 1), prev)))
            rand += paths * rs[a, sl] + (1 - paths) * rf[sl] - COST / 1e4 * dp
        rand /= rs.shape[0]
        rand_red = 1 - max_drawdown(rand) / dd_bh
        # common-shift benchmark: every fund's real position path rotated by the same offset, keeping
        # each fund's trades and the coordination of exits across funds; only the timing moves. Every
        # offset from 63 to L-63 days is used (an exact test, no random draws), so the smallest
        # attainable p-value is 1/(number of offsets + 1).
        L = rand.shape[1]
        off = np.arange(63, L - 63 + 1)
        shift_red = np.empty(len(off))
        for c0 in range(0, len(off), 500):
            o = off[c0:c0 + 500]
            roll = (np.arange(L)[None, :] - o[:, None]) % L
            shift = np.zeros((len(o), L))
            for a in range(rs.shape[0]):
                paths = pos[a, k, sl][roll]
                prev = pos[a, k, sl.start - 1]
                dp = np.abs(np.diff(paths, axis=1, prepend=np.full((len(o), 1), prev)))
                shift += paths * rs[a, sl] + (1 - paths) * rf[sl] - COST / 1e4 * dp
            shift /= rs.shape[0]
            shift_red[c0:c0 + 500] = 1 - max_drawdown(shift) / dd_bh
        cagr = lambda x: np.prod(1 + x) ** (252 / len(x)) - 1
        out.append(dict(sharpe_diff=float(point), lower90=float(lo), dd_red=float(dd_red),
                        cagr_shortfall=float(cagr(bench[sl]) - cagr(strat[k, sl])),
                        random_pct=float((rand_red < dd_red).mean()),
                        shift_pct=float((shift_red < dd_red).mean()), n_shifts=int(len(off)),
                        shift_p=float((1 + (shift_red >= dd_red).sum()) / (len(off) + 1))))
    return out, strat, np.tile(bench, (strat.shape[0], 1))


def main():
    rng = np.random.default_rng(SEED)
    R = {}
    # ---------------------------------------------------------------- study ETFs
    P = load_full_panel(ROOT / "data/raw", opening_holdout=True)   # post-decision read
    hs = holdout_slice(P.dates, "2021-01-01")
    dev = slice(P.s0 + 2, hs.start - 1)
    hold = slice(hs.start, len(P.dates))
    A = len(P.assets)
    pos = np.array([rule_positions(P.close[a], P.dates, P.s0) for a in range(A)])           # (A, 28, T)
    rs = np.array([execution_returns(P.close[a], P.open[a]) for a in range(A)])             # (A, T)
    Rs = np.array([strategy_returns(pos[a], rs[a], P.rf, COST) for a in range(A)])          # (A, 28, T)

    # per-fund family of 140 on development data
    strat140 = Rs.reshape(A * 28, -1)
    bench140 = np.repeat(rs, 28, axis=0)
    labels140 = [f"{P.assets[a]} {n}" for a in range(A) for n in NAMES]
    obs, rw, rcspa = multi_block(strat140, bench140, P.rf, dev, rng)
    dsr, sr0 = dsr_block(strat140, bench140, dev, len(labels140))
    best = int(np.argmax(obs))
    R["dev_per_fund"] = dict(
        n=len(labels140), rc_spa=rcspa, sr0_annual=float(sr0 * np.sqrt(252)),
        best=dict(label=labels140[best], sharpe_diff=float(obs[best]), rw_p=float(rw[best]), dsr=dsr[best]["dsr"]),
        n_rw_sig=int((rw < 0.05).sum()), n_dsr_sig=int(sum(d["dsr"] > 0.95 for d in dsr)),
        named={labels140[i]: dict(sharpe_diff=float(obs[i]), rw_p=float(rw[i]), dsr=dsr[i]["dsr"],
                                  ir_annual=dsr[i]["sr_annual"])
               for i in range(len(labels140)) if labels140[i].split(" ", 1)[1] in NAMED})
    R["dev_pbo"] = {f"embargo_{e}": pbo(strat140[:, dev], bench140[:, dev], P.rf[dev], embargo=e)["pbo"]
                    for e in (0, 20, 63)}
    print("per-fund done")

    # pooled across the five funds
    for period, sl in (("dev", dev), ("hold", hold)):
        res, ps, pb = pooled(Rs, rs, P.rf, pos, sl, rng)
        entry = dict(rules={NAMES[k]: res[k] for k in range(28)})
        dsr_p, sr0p = dsr_block(ps, pb, sl, 28)
        for k in range(28):
            entry["rules"][NAMES[k]]["dsr"] = dsr_p[k]["dsr"]
        if period == "dev":
            o, rwp, rc = multi_block(ps, pb, P.rf, sl, rng)
            for k in range(28):
                entry["rules"][NAMES[k]]["rw_p"] = float(rwp[k])
            entry["rc_spa"] = rc
            entry["pbo"] = {f"embargo_{e}": pbo(ps[:, sl], pb[:, sl], P.rf[sl], embargo=e)["pbo"] for e in (0, 20, 63)}
        R[f"pooled_{period}"] = entry
        print("pooled", period, "done")

    # ---------------------------------------------------------------- S&P 500, 1960-2005
    g = load_series(ROOT / "exploration/data/GSPC.csv", ROOT / "exploration/data/IRX.csv")
    gs = g.index_of("1960-01-01")
    gpos = rule_positions(g.close, g.dates, gs)
    gr = execution_returns(g.close)
    gR = strategy_returns(gpos, gr, g.rf, COST)
    gb = np.tile(gr, (28, 1))
    sl = slice(gs + 2, len(gr))
    o, rwg, rcg = multi_block(gR, gb, g.rf, sl, rng)
    dg, sr0g = dsr_block(gR, gb, sl, 28)
    R["spx"] = dict(rc_spa=rcg, rules={NAMES[k]: dict(sharpe_diff=float(o[k]), rw_p=float(rwg[k]), dsr=dg[k]["dsr"])
                                       for k in range(28)},
                    pbo={f"embargo_{e}": pbo(gR[:, sl], gb[:, sl], g.rf[sl], embargo=e)["pbo"] for e in (0, 20, 63)})
    print("spx done")

    (ROOT / "reports" / "multiple_testing.json").write_text(json.dumps(R, indent=1, default=float))
    write_report(R)


def write_report(R):
    d, pdv, phd, sx = R["dev_per_fund"], R["pooled_dev"], R["pooled_hold"], R["spx"]
    L = ["# Breadth, Deflated Sharpe, Romano–Wolf, Reality Check / SPA and purged PBO", "",
         "**Exploratory, not pre-registered, run after the holdout decision.** Strategies: all 13 SMA and 13 EMA "
         "crossover pairs, a monthly 200-day SMA rule and a daily 250-day SMA rule (28 per fund), each taking its natural "
         "position from the start. Next-open fills (next close for the 1960–2005 index), 5 bps per trade, T-bill interest "
         f"while in cash. Bootstraps: stationary, mean block {BLOCK} days, {N_BOOT:,} resamples (2,000 for intervals); "
         f"random-timing benchmarks as described in section 2. "
         "Deflated Sharpe is computed on each rule's return minus buy and hold (its information ratio), deflated for the "
         "number of rules in the family. Romano–Wolf and SPA use the Sharpe-ratio difference against buy and hold, "
         "studentised. All tests are one-sided (rule better than buy and hold).", "",
         "## 1. Every rule on every fund, 2008–2020 (140 strategies)", "",
         f"- **Reality Check** p = {d['rc_spa']['rc_p']:.2f}; **Hansen SPA** p = {d['rc_spa']['spa_p']:.2f} "
         "(H0: no strategy beats buy and hold).",
         f"- Best strategy: **{d['best']['label']}**, Sharpe difference {d['best']['sharpe_diff']:+.2f}, Romano–Wolf "
         f"p = {d['best']['rw_p']:.2f}, Deflated Sharpe {d['best']['dsr']:.2f}.",
         f"- Romano–Wolf adjusted p below 0.05: **{d['n_rw_sig']} of {d['n']}**. Deflated Sharpe above 0.95: "
         f"**{d['n_dsr_sig']} of {d['n']}** (expected maximum information ratio from {d['n']} trials: "
         f"{d['sr0_annual']:.2f} a year).",
         f"- **PBO** across the 140: {R['dev_pbo']['embargo_0']:.2f} unpurged; {R['dev_pbo']['embargo_20']:.2f} with a "
         f"20-day purge and embargo; {R['dev_pbo']['embargo_63']:.2f} with 63 days.", "",
         "Named rules:", "", "| Strategy | Sharpe vs B&H | Information ratio | Romano–Wolf p | Deflated Sharpe |",
         "|---|---|---|---|---|"]
    for k, x in d["named"].items():
        L.append(f"| {k} | {x['sharpe_diff']:+.2f} | {x['ir_annual']:+.2f} | {x['rw_p']:.2f} | {x['dsr']:.2f} |")
    L += ["", "## 2. Breadth: each rule as one equal-weight strategy across all five funds", "",
          f"Development, 2008–2020: **Reality Check** p = {pdv['rc_spa']['rc_p']:.2f}; **SPA** p = "
          f"{pdv['rc_spa']['spa_p']:.2f}; **PBO** {pdv['pbo']['embargo_0']:.2f} / {pdv['pbo']['embargo_20']:.2f} / "
          f"{pdv['pbo']['embargo_63']:.2f} (embargo 0 / 20 / 63 days).", "",
          f"Two random-timing benchmarks for the drawdown cut: **independent** shuffles each fund's in- and out-of-market "
          f"spells separately (exits scattered across time; {N_RANDOM} random draws), and **common shift** rotates every "
          "fund's actual position path by the same offset (keeping each fund's trades and the coordination of exits across "
          "funds). The common shift uses every offset from 63 days to the period length minus 63 days, an exact test "
          f"with {pdv['rules'][NAMES[0]]['n_shifts']:,} shifts in development and {phd['rules'][NAMES[0]]['n_shifts']:,} "
          "in the holdout; its p-value is (1 + shifts with at least the same drawdown cut) / (shifts + 1). The common "
          f"shift is the fairer benchmark for a multi-fund portfolio. The Bonferroni level for 28 rules is "
          f"p ≤ {0.05 / 28:.4f}.", "",
          "| Rule | Dev: Sharpe vs B&H (90% lower) | Dev: RW p | Dev: DSR | Dev: DD cut | Dev: CAGR short. | Dev: indep. / shift pct | "
          "Holdout: Sharpe vs B&H (90% lower) | Holdout: DD cut | Holdout: CAGR short. | Holdout: indep. pct / shift p |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    order = NAMED + [n for n in NAMES if n not in NAMED]
    for n in order:
        a, b = pdv["rules"][n], phd["rules"][n]
        L.append(f"| {'**' + n + '**' if n in NAMED else n} | {a['sharpe_diff']:+.2f} ({a['lower90']:+.2f}) | {a['rw_p']:.2f} | "
                 f"{a['dsr']:.2f} | {a['dd_red']:.0%} | {a['cagr_shortfall'] * 100:+.1f} pp | {a['random_pct']:.0%} / {a['shift_p']:.4f} | "
                 f"{b['sharpe_diff']:+.2f} ({b['lower90']:+.2f}) | {b['dd_red']:.0%} | {b['cagr_shortfall'] * 100:+.1f} pp | "
                 f"{b['random_pct']:.0%} / {b['shift_p']:.4f} |")
    dv = list(pdv["rules"].values())
    L += ["", f"Development: 90% lower bound above zero in **{sum(x['lower90'] > 0 for x in dv)} of 28**; Romano–Wolf p "
          f"below 0.05 in **{sum(x['rw_p'] < 0.05 for x in dv)}**; Deflated Sharpe above 0.95 in "
          f"**{sum(x['dsr'] > 0.95 for x in dv)}**; drawdown cut beating 95% of random timing in "
          f"**{sum(x['random_pct'] > 0.95 for x in dv)}** (independent) and **{sum(x['shift_pct'] > 0.95 for x in dv)}** "
          f"(common shift), of which significant at the Bonferroni level (p ≤ {0.05 / 28:.4f}): "
          f"**{sum(x['shift_p'] <= 0.05 / 28 for x in dv)}**. Holdout: drawdown cut beating 95% of the common shift in "
          f"**{sum(x['shift_pct'] > 0.95 for x in phd['rules'].values())}**, of which also within a 2-point CAGR shortfall: "
          f"**{sum(x['shift_pct'] > 0.95 and x['cagr_shortfall'] <= 0.02 for x in phd['rules'].values())}**; significant "
          f"at the Bonferroni level: **{sum(x['shift_p'] <= 0.05 / 28 for x in phd['rules'].values())}**.", "",
          "## 3. S&P 500 index, 1960–2005 (28 strategies, outside the study sample)", "",
          f"- **Reality Check** p = {sx['rc_spa']['rc_p']:.2f}; **SPA** p = {sx['rc_spa']['spa_p']:.2f}.",
          f"- **PBO** {sx['pbo']['embargo_0']:.2f} / {sx['pbo']['embargo_20']:.2f} / {sx['pbo']['embargo_63']:.2f} "
          "(embargo 0 / 20 / 63 days).", "", "| Rule | Sharpe vs B&H | Romano–Wolf p | Deflated Sharpe |", "|---|---|---|---|"]
    for n in order:
        x = sx["rules"][n]
        L.append(f"| {'**' + n + '**' if n in NAMED else n} | {x['sharpe_diff']:+.2f} | {x['rw_p']:.2f} | {x['dsr']:.2f} |")
    L += ["", "The S&P 500 index excludes dividends, which flatters rules that spend time in cash.", ""]
    (ROOT / "reports" / "multiple_testing.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
