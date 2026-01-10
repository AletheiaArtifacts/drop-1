# Truthbomb Drop-01 — Qiskit Compilation Blow-Up (Evidence Pack)

This folder contains a reproducible evidence pack showing that, under a pinned toolchain and topology, baseline compilation can inflate quantum circuits (CX count and depth) by large factors.

## Start here
- Evidence summary: `docs/drop01_results.md`
- Integrity checkpoint + hash:
  - `results/drop01_checkpoint_20260109_213756.tar.gz`
  - `results/drop01_checkpoint_20260109_213756.sha256` (verify with `sha256sum -c`)

## What this proves (without overclaiming)
- Under Qiskit 2.2.3 + SABRE layout/routing (opt=3), some circuits inflate by >10× in depth and >10× in CX.
- Some circuits begin with `cx_in=0` yet compile into hundreds of CX after mapping/routing.
- With a 27-qubit topology, circuits exceeding 27 qubits are not routable (tested=0), so topology choice gates what is measurable.


## Integrity
- Checkpoint v2: `results/drop01_checkpoint_20260110_131530.tar.gz`
- sha256: `22b5d11765ecc1d68171b6b4fc0a9bca58e1ffe2e81fefc17e588f4e41b9021f`
