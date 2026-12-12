"""Reconstruction of how the exploration data was downloaded.

The original downloads (29-30 Nov 2026) were run as inline commands and not saved as a script.
This file records the same sources, tickers and date limits so they can be repeated. It writes to
the folder given with --out and never overwrites the archived files in exploration/data/.
Re-downloads will not be byte-identical: Yahoo re-adjusts history and FRED revises its series.

    .venv/bin/python scripts/download_exploration_data.py --out /some/new/folder
"""
import argparse
import subprocess
from pathlib import Path

from mastudy.data import download

YAHOO = [
    # (tickers, start, exclusive end, subfolder)
    (["^GSPC", "SPY", "^IRX"], "1950-01-01", "2006-01-01", "."),               # 29 Nov: pre-study exploration
    (["^FTSE", "^GDAXI", "^N225", "^GSPTSE", "^AORD", "^FCHI"], "1960-01-01", "2021-01-01", "intl"),  # 30 Nov
    (["^GSPC"], "1950-01-01", "2021-01-01", "intl"),                           # 30 Nov: US index for the combined model
]
FRED = {
    "fred": ["UNRATE"],
    "intl": [f"LRHUTTTT{c}M156S" for c in ("GB", "DE", "JP", "CA", "AU", "FR")]
            + [f"IR3TIB01{c}M156N" for c in ("GB", "DE", "JP", "CA", "AU", "FR", "US")]
            + ["IRSTCI01JPM156N"]
            + [f"IRLTLT01{c}M156N" for c in ("GB", "DE", "JP", "CA", "AU", "FR", "US")],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="new folder to write into")
    out = Path(ap.parse_args().out)
    if out.resolve() == (Path(__file__).resolve().parents[1] / "exploration" / "data").resolve():
        raise SystemExit("Refusing to overwrite the archived exploration data")
    for tickers, start, end, sub in YAHOO:
        download(tickers, start, end, out / sub)
    for sub, ids in FRED.items():
        (out / sub).mkdir(parents=True, exist_ok=True)
        for sid in ids:   # full series; every analysis script cuts at 2020-12-31 before use
            subprocess.run(["curl", "-sSf", f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}",
                            "-o", str(out / sub / f"{sid}.csv")], check=True)


if __name__ == "__main__":
    main()
