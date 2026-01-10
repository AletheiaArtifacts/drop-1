# Drop-01 Spec (Frozen)

## Benchmark Source
- Suite: QASMBench (OpenQASM 2.0)
- Source: TBD (repo URL)
- Commit/Tag: TBD

## Subset Rule (anti-cherrypick)
- Include: small/ + medium/ (default)
- Exclude: large/ (initially), unless explicitly justified

## Baselines (pinned)
- Baseline-Typical: Qiskit preset, optimization_level=1
- Baseline-Best: Qiskit preset, optimization_level=3
- Qiskit version: pinned (see env/requirements.txt)

## Topology / Basis
- Target basis: cx + single-qubit gates (IBM-like)
- Coupling map: configs/topology/heavyhex_27.json (placeholder)

## Metrics
- Primary: two-qubit gate count (cx count)
- Secondary: circuit depth
- Optional: runtime, determinism notes, 1Q count

## Reproducibility
- Seed policy: fixed seed(s) and logged configs
- If needed: multi-seed runs and median reporting

This document is the authoritative spec for the Drop-01 verification kit.
