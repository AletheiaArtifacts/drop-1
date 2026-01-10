"""Score raw run artifacts and produce a summary CSV.

This is a stub. Implementation will:
- Read results/runs/*.json
- Aggregate metrics into results/summary/drop01_table.csv
- Compute deltas vs baseline_best_opt3 (and baseline_typical_opt1)
"""

import argparse
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/runs", help="Folder with raw artifacts")
    ap.add_argument("--out", default="results/summary/drop01_table.csv", help="Output CSV path")
    args = ap.parse_args()

    results_dir = Path(args.results)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print("Stub: score.py")
    print(f"Would read artifacts from: {results_dir.resolve()}")
    print(f"Would write summary CSV to: {out_path.resolve()}")
    print("Next: implement aggregation + delta metrics.")

if __name__ == "__main__":
    main()
