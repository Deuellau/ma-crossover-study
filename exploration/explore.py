"""Build the explorer's data from pre-2006 S&P 500 data (outside the study sample).

Run from the project root:  .venv/bin/python exploration/explore.py
Writes JSON files into exploration/site/ for the browser explorer. The page's JavaScript
mirrors mastudy's engine for drawing the selected pair; every reported number comes from here.
"""
import json
from pathlib import Path

import numpy as np

from mastudy.backtest import daily_returns, strategy_returns
from mastudy.data import load_series
from mastudy.grid import EXPLORE_LONGS, EXPLORE_SHORTS, STUDY_LONGS, STUDY_SHORTS, Variant, \
    evaluate_grid, grid_positions, make_grid
from mastudy.metrics import summarize
from mastudy.nulls import bootstrap_paths
from mastudy.pbo import pbo
from mastudy.walkforward import ensemble_position, walk_forward

ROOT = Path(__file__).parent
DATA, OUT = ROOT / "data", ROOT / "site"
OUT.mkdir(exist_ok=True)

COSTS = [0, 5, 10, 20]
BASE_COST, N_SIM, BLOCK, SEED, CHUNK = 5, 500, 10, 20261129, 50

DATASETS = {
    "spy": dict(file="SPY.csv", label="SPY total return", score_start="1996-01-01", train_years=5),
    "gspc": dict(file="GSPC.csv", label="S&P 500 index (price only)", score_start="1960-01-01", train_years=10),
}

VARIANTS = make_grid(EXPLORE_SHORTS, EXPLORE_LONGS)
STUDY_IDX = [j for j, v in enumerate(VARIANTS) if v.short in STUDY_SHORTS and v.long in STUDY_LONGS]
FIXED = VARIANTS.index(Variant("SMA", 50, 200))


def dump(name, obj):
    (OUT / name).write_text(json.dumps(obj, separators=(",", ":")))


def floats(a, d=4):
    return [round(float(x), d) for x in a]


def grid_combos(ser, s0):
    combos = {}
    for cost in COSTS:
        for cash in (1, 0):
            res, bh = evaluate_grid(ser.close[None], ser.rf[None], VARIANTS, s0, cost, bool(cash))
            combos[f"{cost}_{cash}"] = dict(
                bh={k: float(v[0]) for k, v in bh.items()},
                variants=[{k: float(res[k][0, j]) for k in res} for j in range(len(VARIANTS))],
            )
    return combos


def luck_test(ser, s0, real_diff, rng):
    r = daily_returns(ser.close)
    close, rf = bootstrap_paths(r[s0 + 2:], ser.rf[s0 + 2:], len(ser.close), N_SIM, BLOCK, ser.close[0], rng)
    sd = np.concatenate([evaluate_grid(close[a:a + CHUNK], rf[a:a + CHUNK], VARIANTS, s0, BASE_COST)[0]["sharpe_diff"]
                         for a in range(0, N_SIM, CHUNK)])

    def summary(idx):
        idx = np.asarray(idx)
        best_null = sd[:, idx].max(1)
        k = idx[int(np.argmax(real_diff[idx]))]
        return dict(null_best=floats(np.sort(best_null)), p95=float(np.percentile(best_null, 95)),
                    real_best=float(real_diff[k]), real_best_variant=VARIANTS[k].as_list(),
                    pct_rank=float((best_null < real_diff[k]).mean()))

    return dict(full=summary(range(len(VARIANTS))), study=summary(STUDY_IDX),
                variant_p=[round(float((sd[:, j] >= real_diff[j]).mean()), 4) for j in range(len(VARIANTS))])


def walk_forward_block(ser, s0, train_years):
    r = daily_returns(ser.close)
    pos = grid_positions(ser.close, VARIANTS, s0)
    wf_full = walk_forward(pos, r, ser.rf, ser.dates, s0 + 2, train_years, cost_bps=BASE_COST)
    wf_study = walk_forward(pos, r, ser.rf, ser.dates, s0 + 2, train_years, cost_bps=BASE_COST, candidates=STUDY_IDX)
    o = wf_full.oos_start
    assert o == wf_study.oos_start

    ens = ensemble_position(pos, STUDY_IDX)
    series = {
        "wf_full": wf_full.returns,
        "wf_study": wf_study.returns,
        "ensemble": strategy_returns(ens, r, ser.rf, BASE_COST),
        "fixed": strategy_returns(pos[FIXED], r, ser.rf, BASE_COST),
        "bh": r,
    }
    invested = {"wf_full": wf_full.pos, "wf_study": wf_study.pos, "ensemble": ens,
                "fixed": pos[FIXED].astype(float), "bh": np.ones(len(r))}
    bh_sharpe = summarize(r[o:], ser.rf[o:])["sharpe"]
    metrics = {}
    for k, ret in series.items():
        s = summarize(ret[o:], ser.rf[o:])
        metrics[k] = dict(sharpe=float(s["sharpe"]), sharpe_diff=float(s["sharpe"] - bh_sharpe),
                          cagr=float(s["cagr"]), maxdd=float(s["maxdd"]), invested=float(invested[k][o:].mean()))

    idx = np.arange(o, len(r), 5)  # weekly points for the chart
    if idx[-1] != len(r) - 1:
        idx = np.append(idx, len(r) - 1)
    curves = {k: floats(np.cumprod(1 + ret[o:])[idx - o], 5) for k, ret in series.items()}

    sl = slice(s0 + 2, None)
    var_ret = strategy_returns(pos, r, ser.rf, BASE_COST)[:, sl]
    p_full = pbo(var_ret, r[sl], ser.rf[sl], n_blocks=10)
    p_study = pbo(var_ret[STUDY_IDX], r[sl], ser.rf[sl], n_blocks=10)

    def sel_rows(wf):
        return [dict(year=s.test_year, variant=VARIANTS[s.variant].as_list(),
                     train=round(s.train_stat, 4), test=round(s.test_stat, 4)) for s in wf.selections]

    def pbo_out(p):
        return dict(pbo=p["pbo"], n_splits=p["n_splits"], logits=floats(p["logits"], 3),
                    is_best_mean=float(p["is_best"].mean()), oos_best_mean=float(p["oos_best"].mean()))

    return dict(
        train_years=train_years, oos_start=ser.dates[o].strftime("%Y-%m-%d"),
        oos_end=ser.dates[-1].strftime("%Y-%m-%d"),
        dates=[ser.dates[i].strftime("%Y-%m-%d") for i in idx],
        curves=curves, metrics=metrics,
        selections=dict(full=sel_rows(wf_full), study=sel_rows(wf_study)),
        pbo=dict(full=pbo_out(p_full), study=pbo_out(p_study)),
    )


def main():
    grid_out = dict(shorts=list(EXPLORE_SHORTS), longs=list(EXPLORE_LONGS), types=["SMA", "EMA"], costs=COSTS,
                    study=dict(shorts=list(STUDY_SHORTS), longs=list(STUDY_LONGS)), datasets={},
                    variants=[v.as_list() for v in VARIANTS])
    null_out = dict(n_sim=N_SIM, block=BLOCK, cost_bps=BASE_COST, cash=True, datasets={})
    wf_out = dict(cost_bps=BASE_COST, cash=True, study_ensemble=len(STUDY_IDX), datasets={})
    rng = np.random.default_rng(SEED)

    for ds, meta in DATASETS.items():
        ser = load_series(DATA / meta["file"], DATA / "IRX.csv")
        s0 = ser.index_of(meta["score_start"])
        dump(f"series_{ds}.json", dict(
            label=meta["label"], start=ser.dates[0].strftime("%Y-%m-%d"),
            dates=[d.strftime("%Y-%m-%d") for d in ser.dates],
            close=[float(x) for x in ser.close], rf=[float(x) for x in ser.rf], s0=s0))

        combos = grid_combos(ser, s0)
        grid_out["datasets"][ds] = dict(label=meta["label"], score_start=ser.dates[s0 + 2].strftime("%Y-%m-%d"),
                                        score_end=ser.dates[-1].strftime("%Y-%m-%d"), combos=combos)
        real = np.array([v["sharpe_diff"] for v in combos[f"{BASE_COST}_1"]["variants"]])
        null_out["datasets"][ds] = luck_test(ser, s0, real, rng)
        wf_out["datasets"][ds] = wf = walk_forward_block(ser, s0, meta["train_years"])

        f = null_out["datasets"][ds]["full"]
        print(f"{ds}: best {f['real_best_variant']} {f['real_best']:+.3f}, null p95 {f['p95']:.3f}, pct {f['pct_rank']:.3f}")
        print(f"  walk-forward OOS {wf['oos_start']} to {wf['oos_end']}")
        for k, m in wf["metrics"].items():
            print(f"    {k:9s} sharpe {m['sharpe']:.3f} diff {m['sharpe_diff']:+.3f} cagr {m['cagr']:.2%} "
                  f"maxdd {m['maxdd']:.1%} invested {m['invested']:.0%}")
        print(f"  PBO full {wf['pbo']['full']['pbo']:.2f}  study {wf['pbo']['study']['pbo']:.2f}")

    dump("grid.json", grid_out)
    dump("null.json", null_out)
    dump("walkforward.json", wf_out)


if __name__ == "__main__":
    main()
