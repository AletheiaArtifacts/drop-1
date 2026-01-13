# Drop 1 — Artifact Pack (Quantum Optimizer Skeleton) (Qiskit-native)

This repository is the **verification kit skeleton** for Drop-01:
a reproducible benchmark harness to compare:
- **Baselines:** Qiskit preset transpilation (e.g., optimization levels 1 and 3)
- **Our method:** an autotuning/tuning layer (to be implemented)

**Primary metrics**
- Two-qubit gate count (e.g., `cx` count)
- Circuit depth

## Quickstart (target experience)
1) Build:
   ```bash
   docker build -t drop01-qopt .
   ```
2) Run:
   ```bash
   docker run --rm -v "$PWD/results:/app/results" drop01-qopt python scripts/run_suite.py --config configs/suite.yaml
   ```
3) Score:
   ```bash
   docker run --rm -v "$PWD/results:/app/results" drop01-qopt python scripts/score.py
   ```

## Status
This is a **skeleton**: it contains structure, templates, and placeholders.
The implementation will be added next.

## Structure
- `docs/` — spec + reproduce + fairness
- `configs/` — suite selection + baseline settings + topology
- `scripts/` — harness scripts (stubs)
- `vendor/qasmbench/` — pinned snapshot or submodule (placeholder)
- `results/` — outputs (generated)

## Results
- Drop-01 compilation blow-up evidence (auto-generated from probe artifacts): `docs/drop01_results.md`
- Integrity checkpoint: `results/drop01_checkpoint_20260110_131530.tar.gz` (sha256 in `results/drop01_checkpoint_20260110_131530.sha256`)
