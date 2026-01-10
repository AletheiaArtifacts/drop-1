# Reproduce Drop-01 (Target Workflow)

## 1) Build
```bash
docker build -t drop01-qopt .
```

## 2) Run suite
```bash
docker run --rm -v "$PWD/results:/app/results" drop01-qopt \
  python scripts/run_suite.py --config configs/suite.yaml
```

## 3) Score and generate summary table
```bash
docker run --rm -v "$PWD/results:/app/results" drop01-qopt \
  python scripts/score.py --results results/runs --out results/summary/drop01_table.csv
```

## Outputs
- Raw artifacts: `results/runs/`
- Summary CSV: `results/summary/drop01_table.csv`

Notes:
- All pinned versions live in `env/requirements.txt`
- The suite selection is configured in `configs/suite.yaml`
