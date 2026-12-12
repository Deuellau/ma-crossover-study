"""Sensitivity check for a one-day error found during verification.

The registered stage-5 run (scripts/run_holdout.py --open) counted holding intervals from index
h0 + 1, where h0 is the last 2020 trading day. Its first interval therefore runs from the open on
2020-12-31 to the open on 2021-01-04, so one 2020 session is included in the holdout figures,
contrary to the code comment. This script re-evaluates with the window starting one interval later
(first interval wholly inside 2021) and compares every criterion. It reads holdout data after the
decision, for verification only, and does not change the recorded result.

Run from the project root:  .venv/bin/python scripts/holdout_boundary_check.py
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
corrected = rh.strip(rh.evaluate(P, h0 + 1, np.random.default_rng(rh.SEED)))
stored = json.loads((rh.ROOT / "reports/holdout/results.json").read_text())

L = ["# Holdout window boundary check", "", __doc__.split("Run from")[0].strip(), "",
     f"Registered run: first counted interval {P.dates[h0].date()} open → {P.dates[h0 + 1].date()} open. "
     f"Corrected: first interval {P.dates[h0 + 1].date()} open → {P.dates[h0 + 2].date()} open.", "",
     "| Asset | Candidate | C1 | C2 | C3 | C4 | Approved | Sharpe vs B&H | Drawdown reduction | Random-timing pct |",
     "|---|---|---|---|---|---|---|---|---|---|"]
changed = 0
yn = lambda b: "pass" if b else "fail"
for a in stored:
    for c in stored[a]:
        s, n = stored[a][c], corrected[a][c]
        flags = [(s["c1"]["passed"], n["c1"]["passed"]), (s["c2"]["passed"], n["c2"]["passed"]),
                 (s["c3"]["passed"], n["c3"]["passed"]), (s["c4"]["passed"], n["c4"]["passed"]), (s["passed"], n["passed"])]
        changed += sum(x != y for x, y in flags)
        cell = lambda x, y: yn(x) if x == y else f"{yn(x)} → **{yn(y)}**"
        L.append(f"| {a} | {c} | " + " | ".join(cell(x, y) for x, y in flags) +
                 f" | {s['sharpe_diff']:+.3f} → {n['sharpe_diff']:+.3f} | {s['dd_reduction']:.1%} → {n['dd_reduction']:.1%} | "
                 f"{s['random_pct']:.2%} → {n['random_pct']:.2%} |")
L += ["", f"Criterion outcomes that change: **{changed}**. Approved combinations: registered "
      f"{sum(stored[a][c]['passed'] for a in stored for c in stored[a])}, corrected "
      f"{sum(corrected[a][c]['passed'] for a in corrected for c in corrected[a])}.", ""]
(rh.ROOT / "reports/holdout/boundary_check.md").write_text("\n".join(L))
(rh.ROOT / "reports/holdout/boundary_check.json").write_text(json.dumps(dict(changed=changed, corrected=corrected), indent=1, default=float))
print("\n".join(L[-14:]))
