"""Stages 1-4 of the registered study, on the development period only (data cut at 2020-12-31).

  1. Event study (RQ1)
  2. Best-of-grid null distribution (RQ1, RQ3)
  3. Regime analysis, observed and simulated (RQ2, RQ4)
  4. Walk-forward, PBO, candidate screening and robustness (RQ5, screening for RQ6)

Run from the project root:  .venv/bin/python scripts/run_development.py
Writes reports/development/results.json, reports/development/figures/*.png and
reports/development_results.md. The holdout is never loaded.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from mastudy.backtest import execution_returns, strategy_returns
from mastudy.events import benjamini_hochberg, benjamini_yekutieli, entry_days, event_test, forward_returns
from mastudy.grid import Variant, evaluate_grid, grid_positions, make_grid
from mastudy.metrics import round_trips, summarize, whipsaws
from mastudy.nulls import bootstrap_panel
from mastudy.pbo import pbo
from mastudy.regimes import REGIMES, crash_episodes, exit_lag, regime_labels
from mastudy.signals import crossover_state, moving_average
from mastudy import simulate
from mastudy.study import DEV_END, load_development_panel
from mastudy.walkforward import ensemble_position, walk_forward

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "reports" / "development"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

SEED = 20261130
COST = 5
N_NULL = 1000
CHUNK = 50
HORIZONS = (5, 20, 60)
EVENT_BLOCK = {5: 20, 20: 20, 60: 60}
N_BOOT_EVENTS = 2000
N_SIM_REGIME = 200

V = make_grid()
NV = len(V)
FIXED = V.index(Variant("SMA", 50, 200))
NEIGHBOURS = [V.index(Variant("SMA", 20, 200)), V.index(Variant("SMA", 50, 100)), V.index(Variant("EMA", 50, 200))]
SMA_IDX = [j for j, v in enumerate(V) if v.kind == "SMA"]
EMA_IDX = [j for j, v in enumerate(V) if v.kind == "EMA"]
ALL_IDX = list(range(NV))

plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "font.size": 9})
BLUE, ORANGE, AQUA, GREY, RED = "#257de0", "#f47230", "#00b894", "#8b94a3", "#c9302f"


def fnum(x, d=3):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), d)


def states_for(close):
    """Crossover state (after each close) for every variant: (V, T)."""
    m = {}
    out = []
    for v in V:
        for w in (v.short, v.long):
            m.setdefault((v.kind, w), moving_average(close, v.kind, w))
        out.append(crossover_state(m[(v.kind, v.short)], m[(v.kind, v.long)], P.s0))
    return np.array(out)


def window_metrics(ret, bh, rf, sl, pos=None):
    s, b = summarize(ret[sl], rf[sl]), summarize(bh[sl], rf[sl])
    out = dict(sharpe=fnum(s["sharpe"]), sharpe_diff=fnum(s["sharpe"] - b["sharpe"]), cagr=fnum(s["cagr"], 4),
               bh_cagr=fnum(b["cagr"], 4), maxdd=fnum(s["maxdd"], 4), bh_maxdd=fnum(b["maxdd"], 4),
               dd_reduction=fnum(1 - s["maxdd"] / b["maxdd"], 3), cagr_shortfall=fnum(b["cagr"] - s["cagr"], 4))
    if pos is not None:
        out["invested"] = fnum(np.mean(pos[sl]), 3)
        out["entries_per_year"] = fnum((np.diff(pos[sl]) > 0).sum() / (len(pos[sl]) / 252), 2)
    return out


# ------------------------------------------------------------------ load (holdout guard inside)
P = load_development_panel(RAW)
assert P.dates.max() <= DEV_END
A, T = P.close.shape
SCORED = slice(P.s0 + 2, None)
rng = np.random.default_rng(SEED)
R = {}  # results

R["panel"] = dict(assets=list(P.assets), first=str(P.dates[0].date()), last=str(P.dates[-1].date()), days=T,
                  scoring_start=str(P.dates[P.s0].date()), first_scored_day=str(P.dates[P.s0 + 2].date()))
print("Panel", R["panel"])

r_exec = np.array([execution_returns(P.close[a], P.open[a]) for a in range(A)])
pos = np.array([grid_positions(P.close[a], V, P.s0) for a in range(A)])          # (A, V, T)
state = np.array([states_for(P.close[a]) for a in range(A)])                     # (A, V, T)
var_ret = np.array([strategy_returns(pos[a], r_exec[a], P.rf, COST) for a in range(A)])  # (A, V, T)

real = np.zeros((A, NV))
for a in range(A):
    res, bh = evaluate_grid(P.close[a][None], P.rf[None], V, P.s0, COST, open_=P.open[a][None])
    real[a] = res["sharpe_diff"][0]
R["grid"] = {P.assets[a]: {V[j].label: fnum(real[a, j]) for j in range(NV)} for a in range(A)}

# ------------------------------------------------------------------ stage 1: event study
print("Stage 1: event study")
ev_rows = []
for a in range(A):
    for h in HORIZONS:
        f = forward_returns(P.open[a], h)
        lo, hi = P.s0, T - 1 - h
        for j in range(NV):
            e = entry_days(state[a, j])
            res = event_test(f, e, lo, hi, rng, N_BOOT_EVENTS, EVENT_BLOCK[h])
            ev_rows.append(dict(asset=P.assets[a], variant=V[j].label, h=h, **{k: fnum(v, 5) for k, v in res.items()}))
ev = pd.DataFrame(ev_rows)
ev["bh_excess"] = benjamini_hochberg(ev.p_excess.to_numpy(float), 0.10)
ev["by_excess"] = benjamini_yekutieli(ev.p_excess.to_numpy(float), 0.10)
ev["bh_hit"] = benjamini_hochberg(ev.p_hit.to_numpy(float), 0.10)
R["events"] = dict(
    n_tests=len(ev), n_raw_p05=int((ev.p_excess < 0.05).sum()), n_bh=int(ev.bh_excess.sum()), n_by=int(ev.by_excess.sum()),
    n_bh_hit=int(ev.bh_hit.sum()),
    share_positive_excess=fnum((ev.excess > 0).mean()),
    by_horizon={int(h): dict(mean_excess=fnum(g.excess.mean(), 5), share_positive=fnum((g.excess > 0).mean()),
                             mean_events=fnum(g.n_events.mean(), 1)) for h, g in ev.groupby("h")},
    by_asset={a: dict(mean_excess_20d=fnum(g[g.h == 20].excess.mean(), 5), share_positive=fnum((g.excess > 0).mean()))
              for a, g in ev.groupby("asset")},
    significant=ev[ev.bh_excess].to_dict("records"),
    smallest_p=ev.nsmallest(5, "p_excess").to_dict("records"),
)
ev.to_csv(OUT / "event_study.csv", index=False)

# ------------------------------------------------------------------ stage 2: best-of-grid null
print("Stage 2: null distributions")
r_pool = P.close[:, 1:] / P.close[:, :-1] - 1
gap_pool = P.open[:, 1:] / P.close[:, :-1] - 1
rf_pool = P.rf[1:]


def run_null(make_chunk, n):
    out = np.zeros((n, A, NV))
    for c0 in range(0, n, CHUNK):
        close, opens, rf = make_chunk(min(CHUNK, n - c0))
        for a in range(A):
            out[c0:c0 + len(close), a] = evaluate_grid(close[:, a], rf, V, P.s0, COST, open_=opens[:, a])[0]["sharpe_diff"]
    return out


def boot_chunk(block):
    return lambda n: bootstrap_panel(r_pool, gap_pool, rf_pool, T, n, block, P.close[:, 0], rng)


logr = np.log(1 + r_pool)
mu, sig, corr = logr.mean(1), logr.std(1, ddof=1), np.corrcoef(logr)
gap_sd = gap_pool.std(1, ddof=1)


def gbm_chunk(n):
    close = simulate.gbm_joint(mu, sig, corr, T, n, rng)
    close *= P.close[:, 0][None, :, None] / 100.0
    opens = np.empty_like(close)
    opens[:, :, 0] = close[:, :, 0]
    opens[:, :, 1:] = close[:, :, :-1] * (1 + gap_sd[None, :, None] * rng.standard_normal((n, A, T - 1)))
    return close, opens, np.tile(P.rf, (n, 1))


nulls = {"bootstrap": run_null(boot_chunk(10), N_NULL), "gbm": run_null(gbm_chunk, N_NULL),
         "bootstrap_b5": run_null(boot_chunk(5), N_NULL), "bootstrap_b20": run_null(boot_chunk(20), N_NULL)}
best_real = float(real.max())
best_where = np.unravel_index(real.argmax(), real.shape)
R["null"] = dict(real_best=fnum(best_real), real_best_variant=f"{P.assets[best_where[0]]} {V[best_where[1]].label}")
for name, sd in nulls.items():
    best = sd.reshape(N_NULL, -1).max(1)
    R["null"][name] = dict(
        p95=fnum(np.percentile(best, 95)), pct_rank=fnum((best < best_real).mean()), median=fnum(np.median(best)),
        per_asset={P.assets[a]: dict(real_best=fnum(real[a].max()), real_best_variant=V[int(real[a].argmax())].label,
                                     p95=fnum(np.percentile(sd[:, a].max(1), 95)),
                                     pct_rank=fnum((sd[:, a].max(1) < real[a].max()).mean())) for a in range(A)})
sig_both = (real > np.percentile(nulls["bootstrap"].reshape(N_NULL, -1).max(1), 95)) & \
           (real > np.percentile(nulls["gbm"].reshape(N_NULL, -1).max(1), 95))
R["null"]["n_significant_variants"] = int(sig_both.sum())
R["null"]["variant_p_bootstrap"] = {P.assets[a]: {V[j].label: fnum((nulls["bootstrap"][:, a, j] >= real[a, j]).mean())
                                                  for j in range(NV)} for a in range(A)}

# ------------------------------------------------------------------ stage 3: regimes
print("Stage 3: regimes")
labels = np.array([regime_labels(P.close[a]) for a in range(A)])
reg = {}
for a in range(A):
    name = P.assets[a]
    lab_hold = np.r_[-1, labels[a][:-1]]  # regime known at the close before each holding day
    f20 = forward_returns(P.open[a], 20)
    rows = {}
    for k, rname in enumerate(REGIMES):
        days = np.where((lab_hold == k) & (np.arange(T) >= P.s0 + 2))[0]
        evd = np.where((labels[a] == k) & (np.arange(T) >= P.s0) & (np.arange(T) < T - 21))[0]
        if len(days) == 0:
            rows[rname] = dict(days=0)
            continue
        base20 = np.nanmean(f20[evd]) if len(evd) else np.nan
        per_var = []
        for j in range(NV):
            e = entry_days(state[a, j])
            ev_days = evd[e[evd]]
            trips = round_trips(pos[a, j], r_exec[a], COST)
            ws = sum(1 for t0, n, rr in trips if n <= 10 and rr < 0 and lab_hold[t0] == k)
            per_var.append(dict(
                excess_vs_bh_ann=float(np.mean(var_ret[a, j, days] - r_exec[a, days]) * 252),
                fwd20_excess=float(np.mean(f20[ev_days]) - base20) if len(ev_days) else np.nan,
                n_events=len(ev_days), whipsaws=ws))
        dfv = pd.DataFrame(per_var)
        ens = ensemble_position(pos[a], ALL_IDX)
        ens_ret = strategy_returns(ens, r_exec[a], P.rf, COST)
        rows[rname] = dict(
            days=int(len(days)),
            mean_excess_vs_bh_ann=fnum(dfv.excess_vs_bh_ann.mean(), 4),
            fixed_excess_vs_bh_ann=fnum(per_var[FIXED]["excess_vs_bh_ann"], 4),
            ensemble_excess_vs_bh_ann=fnum(np.mean(ens_ret[days] - r_exec[a, days]) * 252, 4),
            mean_fwd20_excess=fnum(np.nanmean(dfv.fwd20_excess), 5),
            events=int(dfv.n_events.sum()),
            whipsaws_sma=int(dfv.whipsaws[SMA_IDX].sum()), whipsaws_ema=int(dfv.whipsaws[EMA_IDX].sum()))
    eps = crash_episodes(P.close[a], 0.20, start=P.s0)
    lags = []
    for pk, tr in eps:
        row = dict(peak=str(P.dates[pk].date()), trough=str(P.dates[tr].date()), depth=fnum(P.close[a, tr] / P.close[a, pk] - 1))
        sma_l = [exit_lag(state[a, j], P.close[a], pk, tr) for j in SMA_IDX]
        ema_l = [exit_lag(state[a, j], P.close[a], pk, tr) for j in EMA_IDX]
        pairs = [(s, e) for s, e in zip(sma_l, ema_l) if s is not None and e is not None]
        row.update(sma_median=fnum(np.median([s for s, _ in pairs])) if pairs else None,
                   ema_median=fnum(np.median([e for _, e in pairs])) if pairs else None,
                   ema_earlier_share=fnum(np.mean([e > s for s, e in pairs])) if pairs else None,
                   pairs_in_market=len(pairs),
                   fixed_50_200=fnum(exit_lag(state[a, FIXED], P.close[a], pk, tr)))
        lags.append(row)
    reg[name] = dict(regimes=rows, crash_episodes=lags,
                     whipsaws_total_sma=int(sum(whipsaws(pos[a, j], r_exec[a], COST) for j in SMA_IDX)),
                     whipsaws_total_ema=int(sum(whipsaws(pos[a, j], r_exec[a], COST) for j in EMA_IDX)))
R["regimes"] = reg

# simulated regimes (mechanism check; close execution, no cash, 5 bps)
sim_T = 600 + 252 * 6
sr = np.random.default_rng(SEED + 1)
models = {
    "Steady bull": simulate.gbm(0.10 / 252, 0.12 / np.sqrt(252), sim_T, N_SIM_REGIME, sr),
    "Sudden crash": simulate.jump_diffusion(0.08 / 252, 0.15 / np.sqrt(252), 1 / 500, -0.15, 0.05, sim_T, N_SIM_REGIME, sr),
    "Range-bound": simulate.ou_price(0.02, 0.012, sim_T, N_SIM_REGIME, sr),
    "Regime switching": simulate.markov_switching([0.12 / 252, -0.25 / 252, 0.0],
                                                  [0.12 / np.sqrt(252), 0.25 / np.sqrt(252), 0.35 / np.sqrt(252)],
                                                  np.array([[0.995, 0.003, 0.002], [0.02, 0.97, 0.01], [0.02, 0.01, 0.97]]),
                                                  sim_T, N_SIM_REGIME, sr)[0],
}
sim_out = {}
zero_rf = np.zeros((N_SIM_REGIME, sim_T))
for mname, closes in models.items():
    res, bh = evaluate_grid(closes, zero_rf, V, 600, COST)
    rr = execution_returns(closes)
    ws = np.zeros((N_SIM_REGIME, NV))
    for i in range(0, N_SIM_REGIME, 4):  # whipsaws on every 4th path to bound runtime
        pp = grid_positions(closes[i], V, 600)
        ws[i] = [whipsaws(pp[j, 602:], rr[i, 602:], COST) for j in range(NV)]
    ws = ws[::4]
    yrs = (sim_T - 602) / 252
    sim_out[mname] = {kind: dict(
        sharpe_diff=fnum(res["sharpe_diff"][:, idx].mean()),
        dd_reduction=fnum(np.mean(1 - res["maxdd"][:, idx] / bh["maxdd"][:, None])),
        entries_per_year=fnum(res["trades"][:, idx].mean() / yrs, 2),
        whipsaws_per_year=fnum(ws[:, idx].mean() / yrs, 2)) for kind, idx in (("SMA", SMA_IDX), ("EMA", EMA_IDX))}
R["simulated_regimes"] = sim_out

# ------------------------------------------------------------------ stage 4: walk-forward, PBO, screening, robustness
print("Stage 4: walk-forward, PBO, candidates")
wf = {}
for a in range(A):
    name = P.assets[a]
    wf[name] = {}
    for ty in (3, 5, 7):
        w = walk_forward(pos[a], r_exec[a], P.rf, P.dates, P.s0 + 2, ty, cost_bps=COST)
        sl = slice(w.oos_start, None)
        wf[name][ty] = dict(oos_from=str(P.dates[w.oos_start].date()),
                            **window_metrics(w.returns, r_exec[a], P.rf, sl, w.pos),
                            picks=[dict(year=s.test_year, pick=V[s.variant].label, train=fnum(s.train_stat), test=fnum(s.test_stat))
                                   for s in w.selections])
        if ty == 5:
            wf[name]["_curve5"] = (w.oos_start, w.returns)
R["walk_forward"] = {k: {ty: v for ty, v in d.items() if ty != "_curve5"} for k, d in wf.items()}

R["pbo"] = {}
for a in range(A):
    p = pbo(var_ret[a][:, SCORED], r_exec[a][SCORED], P.rf[SCORED])
    R["pbo"][P.assets[a]] = dict(pbo=fnum(p["pbo"]), is_best=fnum(p["is_best"].mean()), oos_best=fnum(p["oos_best"].mean()))
    R["pbo"][P.assets[a]]["_logits"] = p["logits"]
full_var = var_ret.reshape(A * NV, T)[:, SCORED]
full_bench = np.repeat(r_exec, NV, axis=0)[:, SCORED]
pf = pbo(full_var, full_bench, P.rf[SCORED])
R["pbo"]["ALL (130)"] = dict(pbo=fnum(pf["pbo"]), is_best=fnum(pf["is_best"].mean()), oos_best=fnum(pf["oos_best"].mean()))

cand = {}
for a in range(A):
    name = P.assets[a]
    ens = ensemble_position(pos[a], ALL_IDX)
    series = {
        "Fixed SMA 50/200": (var_ret[a, FIXED], pos[a, FIXED].astype(float)),
        "Ensemble": (strategy_returns(ens, r_exec[a], P.rf, COST), ens),
        "Ensemble (SMA half)": (strategy_returns(ensemble_position(pos[a], SMA_IDX), r_exec[a], P.rf, COST), ensemble_position(pos[a], SMA_IDX)),
        "Ensemble (EMA half)": (strategy_returns(ensemble_position(pos[a], EMA_IDX), r_exec[a], P.rf, COST), ensemble_position(pos[a], EMA_IDX)),
    }
    for j in NEIGHBOURS:
        series[f"Neighbour {V[j].label}"] = (var_ret[a, j], pos[a, j].astype(float))
    cand[name] = {k: window_metrics(rt, r_exec[a], P.rf, SCORED, ps) for k, (rt, ps) in series.items()}
    for k in ("Fixed SMA 50/200", "Ensemble"):
        cand[name][k]["passes_screen"] = bool(cand[name][k]["maxdd"] > cand[name][k]["bh_maxdd"])
    cand[name]["_curves"] = {k: series[k][0] for k in ("Fixed SMA 50/200", "Ensemble")}
R["candidates"] = {k: {kk: vv for kk, vv in d.items() if kk != "_curves"} for k, d in cand.items()}

# robustness for the two candidates
rob = {}
for a in range(A):
    name = P.assets[a]
    rob[name] = {}
    ens = ensemble_position(pos[a], ALL_IDX)
    quarter = np.round(ens * 4) / 4
    for label, p_ in (("Fixed SMA 50/200", pos[a, FIXED].astype(float)), ("Ensemble", ens), ("Ensemble (quarters)", quarter)):
        d = {}
        for cost in (0, 5, 10, 20):
            for cash in (True, False):
                rt = strategy_returns(p_, r_exec[a], P.rf, cost, cash)
                m = window_metrics(rt, r_exec[a], P.rf, SCORED)
                d[f"{cost}bps_{'cash' if cash else 'nocash'}"] = dict(sharpe_diff=m["sharpe_diff"], dd_reduction=m["dd_reduction"],
                                                                         cagr_shortfall=m["cagr_shortfall"])
        for shift in (1, 2):
            sl = slice(P.s0 + 2 + 252 * shift, None)
            m = window_metrics(strategy_returns(p_, r_exec[a], P.rf, COST), r_exec[a], P.rf, sl)
            d[f"start_plus_{shift}y"] = dict(sharpe_diff=m["sharpe_diff"], dd_reduction=m["dd_reduction"], cagr_shortfall=m["cagr_shortfall"])
        rob[name][label] = d
R["robustness"] = rob

bil = pd.read_csv(RAW / "BIL.csv", index_col=0, parse_dates=True)["Close"]
bil = bil[(bil.index >= P.dates[P.s0]) & (bil.index <= DEV_END)]
rf_s = pd.Series(P.rf, index=P.dates)[(P.dates >= P.dates[P.s0])]
R["cash_check"] = dict(bil_ann=fnum((bil.iloc[-1] / bil.iloc[0]) ** (252 / len(bil)) - 1, 4),
                       irx_ann=fnum(np.prod(1 + rf_s.to_numpy()) ** (252 / len(rf_s)) - 1, 4))

# ------------------------------------------------------------------ figures
print("Figures")
# 1. heatmaps
shorts, longs = [5, 10, 20, 50], [20, 50, 100, 200]
fig, axes = plt.subplots(2, A, figsize=(13, 5), constrained_layout=True)
for a in range(A):
    for r_, kind in enumerate(("SMA", "EMA")):
        M = np.full((4, 4), np.nan)
        for j, v in enumerate(V):
            if v.kind == kind:
                M[shorts.index(v.short), longs.index(v.long)] = real[a, j]
        ax = axes[r_, a]
        im = ax.imshow(M, cmap="RdBu", vmin=-0.6, vmax=0.6)
        ax.set_xticks(range(4), longs); ax.set_yticks(range(4), shorts); ax.grid(False)
        ax.set_title(f"{P.assets[a]} {kind}")
        for i in range(4):
            for k in range(4):
                if not np.isnan(M[i, k]):
                    ax.text(k, i, f"{M[i, k]:+.2f}", ha="center", va="center", fontsize=7,
                            color="white" if abs(M[i, k]) > 0.35 else "black")
        if a == 0:
            ax.set_ylabel("short window")
        if r_ == 1:
            ax.set_xlabel("long window")
fig.colorbar(im, ax=axes, shrink=0.6, label="Sharpe vs buy and hold")
fig.suptitle("Development period: Sharpe difference vs buy and hold, 5 bps, T-bills while flat")
fig.savefig(FIG / "1_heatmaps.png"); plt.close(fig)

# 2. null distributions
fig, ax = plt.subplots(figsize=(8, 3.6))
for name, col in (("bootstrap", GREY), ("gbm", AQUA)):
    best = nulls[name].reshape(N_NULL, -1).max(1)
    ax.hist(best, bins=40, alpha=0.6, color=col, label=f"{'Block bootstrap' if name == 'bootstrap' else 'GBM'} (95th pct {np.percentile(best, 95):.2f})")
ax.axvline(best_real, color=BLUE, lw=2.5, label=f"Real best: {R['null']['real_best_variant']} {best_real:+.2f}")
ax.set_xlabel("Best Sharpe vs buy and hold across 130 variants"); ax.set_ylabel("Simulated histories")
ax.legend(frameon=False); ax.set_title("Best-of-grid under no timing signal")
fig.tight_layout(); fig.savefig(FIG / "2_null.png"); plt.close(fig)

# 3. candidates and walk-forward, growth of $1
fig, axes = plt.subplots(1, A, figsize=(14, 3.4), sharey=False)
for a in range(A):
    ax = axes[a]
    d = P.dates[P.s0 + 2:]
    ax.plot(d, np.cumprod(1 + r_exec[a][SCORED]), color=GREY, lw=1.3, ls="--", label="Buy and hold")
    for (k, col) in (("Fixed SMA 50/200", BLUE), ("Ensemble", ORANGE)):
        ax.plot(d, np.cumprod(1 + cand[P.assets[a]]["_curves"][k][SCORED]), color=col, lw=1.4, label=k)
    o, wr = wf[P.assets[a]]["_curve5"]
    base = np.cumprod(1 + cand[P.assets[a]]["_curves"]["Ensemble"][SCORED])[o - (P.s0 + 2) - 1]
    ax.plot(P.dates[o:], base * np.cumprod(1 + wr[o:]), color=AQUA, lw=1.4, label="Walk-forward (from 2014)")
    ax.set_yscale("log"); ax.set_title(P.assets[a])
    if a == 0:
        ax.legend(frameon=False, fontsize=7)
fig.suptitle("Development period, growth of $1 (walk-forward line starts at the ensemble's 2014 value for comparison)")
fig.tight_layout(); fig.savefig(FIG / "3_candidates.png"); plt.close(fig)

# 4. PBO
fig, axes = plt.subplots(1, A, figsize=(13, 2.6), sharey=True)
for a in range(A):
    lg = R["pbo"][P.assets[a]]["_logits"]
    axes[a].hist(lg, bins=20, color=GREY)
    axes[a].axvline(0, color=RED, lw=1.2)
    axes[a].set_title(f"{P.assets[a]}: PBO {R['pbo'][P.assets[a]]['pbo']:.2f}")
axes[0].set_ylabel("Splits")
fig.supxlabel("Logit of out-of-sample rank of the in-sample winner (left of red line = bottom half)")
fig.tight_layout(); fig.savefig(FIG / "4_pbo.png"); plt.close(fig)
for a in range(A):
    R["pbo"][P.assets[a]].pop("_logits")

(OUT / "results.json").write_text(json.dumps(R, indent=1, default=str))
print("Done")
