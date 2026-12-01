"""Would the decision change if the registered sizing decision had been made before the holdout?

The protocol required a development-period choice between fixed-fraction and volatility-targeted
sizing, applied to all candidates. It was not made before stage 5, so the registered run used
fixed fraction. Under the rule fixed in reports/followups_plan.md, volatility targeting wins on
development data. This script applies all four criteria to the holdout with volatility-targeted
sizing, on the registered window and on the corrected one. Post-decision; descriptive only.

Run from the project root:  .venv/bin/python scripts/holdout_sizing_check.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_holdout as rh  # noqa: E402
from mastudy.study import load_full_panel  # noqa: E402

P = load_full_panel(rh.RAW, opening_holdout=True)
h0 = int(np.searchsorted(P.dates, pd.Timestamp("2021-01-01"))) - 1
runs = {"registered window": rh.strip(rh.evaluate(P, h0, np.random.default_rng(rh.SEED), scaled=True)),
        "corrected window": rh.strip(rh.evaluate(P, h0 + 1, np.random.default_rng(rh.SEED), scaled=True))}
stored = json.loads((rh.ROOT / "reports/holdout/results.json").read_text())
yn = lambda b: "pass" if b else "fail"
L = ["# Holdout with volatility-targeted sizing", "", __doc__.split("Run from")[0].strip(), ""]
for label, res in runs.items():
    L += [f"## {label.capitalize()}", "",
          "| Asset | Candidate | 1 | 2 | 3 | 4 | Approved | Sharpe vs B&H | Bonferroni lower bound | Drawdown reduction | CAGR shortfall | Random-timing pct | Full-sample max DD |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a in res:
        for c, x in res[a].items():
            L.append(f"| {a} | {c} | {yn(x['c1']['passed'])} | {yn(x['c2']['passed'])} | {yn(x['c3']['passed'])} | {yn(x['c4']['passed'])} | "
                     f"**{'yes' if x['passed'] else 'no'}** | {x['sharpe_diff']:+.2f} | {x['ci_lower_bonferroni']:+.2f} | {x['dd_reduction']:.0%} | "
                     f"{x['cagr_shortfall']:+.1%} | {x['random_pct']:.1%} | {x['c4']['full_sample_maxdd']:.1%} |")
    n = sum(x["passed"] for d in res.values() for x in d.values())
    L += ["", f"Approved: **{n} of 10** (registered fixed-fraction run: "
          f"{sum(x['passed'] for d in stored.values() for x in d.values())} of 10).", ""]
(rh.ROOT / "reports/holdout/sizing_check.md").write_text("\n".join(L))
(rh.ROOT / "reports/holdout/sizing_check.json").write_text(json.dumps(runs, indent=1, default=float))
print("\n".join(L[4:]))
