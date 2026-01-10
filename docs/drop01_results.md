# Truth Drop 01 — Compilation Blow-Up Evidence (QASMBench + Qiskit)

## Reproducible setup
- Python: `Python 3.10.12`
- Qiskit: `2.2.3`
- Topology: `configs/topology/heavyhex_27.json` (sha256 `35bf6192b711838d5d5db1dc9197bea181f6dae9cfd8d5a5f86389866dc55f56`)
- QASMBench commit: `357b942396d5c2b7cbc1c229c585a6ef5ccaebac`

## What was measured
- For each circuit, the probe runs **SABRE layout + SABRE routing** at **optimization level 3** across seeds **0..15** (unless noted).
- The probe records **input CX/depth** from the original circuit and the probe’s reported **BEST** compiled outcome.

## Baseline comparison: Qiskit opt1 vs opt3 (SABRE+SABRE)

We ran the same benchmark suite (24 circuits; seeds 0..15) under two Qiskit preset baselines:

- `qiskit_opt1_sabre_sabre`
- `qiskit_opt3_sabre_sabre`

### Key finding: opt3 is not “simply better”
- **CX count:** In this run, opt3 produced **equal-or-lower CX** than opt1 for every measured circuit.
- **Depth:** However, opt3 can be **substantially worse** for depth on heavy circuits.

High-signal examples:
- `vqe_n24`: CX **2,270,689 → 2,080,722** (opt3 lower), but depth **1,695,067 → 2,073,041** (**+377,974**).
- `bwt_n21`: depth **501,615 → 525,989** (**+24,374**).
- Additional depth increases under opt3 include: `square_root_n18`, `multiplier_n15`, `sat_n11`, `knn_n25`, `swap_test_n25`, `bv_n19`, `qram_n20`, `qec9xz_n17`.

Interpretation: “higher optimization level” can shift cost between metrics; it is not a guarantee of improvement across both CX and depth.

## Why this matters
Why this matters: on a fixed, public benchmark set (QASMBench, pinned commit 357b9423) under a pinned toolchain (Python 3.10.12, Qiskit 2.2.3) and a pinned 27-qubit topology (heavyhex_27, sha256 35bf…55f56), baseline compilation can *systematically* inflate circuits in ways that directly impact feasibility and cost. In our probes (SABRE layout + SABRE routing, opt=3, seeds 0..15), we observe blow-ups like bwt_n21 expanding from 21,200 CX to 543,759 CX (25.65×) and from depth 53,601 to 525,989 (9.81×), and square_root_n18 expanding from 118 CX to 2,069 (17.53×) and from depth 203 to 2,889 (14.23×). Even more starkly, bigadder_n18 increases depth from 4 to 297 (74.25×). Some circuits begin with cx_in=0 but still compile into hundreds of two-qubit gates (e.g., sat_n11 produces 466 CX), showing that “no entangling gates” in a logical description does not imply “cheap” after mapping and routing. We also record a clear constraint boundary: large circuits exceeding 27 qubits are skipped (tested=0) under heavyhex_27, demonstrating that topology choice alone can gate what is even measurable. All outputs are packaged with sha256 manifests and a portable evidence bundle so these claims can be independently reproduced.


## Headline results (high-signal examples)
- **Largest absolute CX**: `vqe_n24` → cx_out **2,080,722**, depth_out **2,073,041** (seed 3).

### Worst blow-ups (multipliers)
- `bwt_n21`: CX 21,200 → 543,759 (**25.65×**); depth 53,601 → 525,989 (seed 7).
- `multiply_n13`: CX 4 → 79 (**19.75×**); depth 8 → 102 (seed 4).
- `qram_n20`: CX 16 → 288 (**18.00×**); depth 24 → 321 (seed 6).
- `square_root_n18`: CX 118 → 2,069 (**17.53×**); depth 203 → 2,889 (seed 0).
- `multiplier_n15`: CX 30 → 451 (**15.03×**); depth 49 → 499 (seed 14).

### Depth blow-ups (multipliers)
- `bigadder_n18`: depth 4 → 297 (**74.25×**); CX 0 → 217 (seed 12).
- `knn_n25`: depth 15 → 241 (**16.07×**); CX 0 → 126 (seed 10).
- `swap_test_n25`: depth 15 → 241 (**16.07×**); CX 0 → 126 (seed 10).
- `sat_n11`: depth 51 → 794 (**15.57×**); CX 0 → 466 (seed 4).
- `square_root_n18`: depth 203 → 2,889 (**14.23×**); CX 118 → 2,069 (seed 0).

### “CX appears from nowhere” (cx_in = 0 but cx_out > 0)
- `sat_n11`: cx_in 0 → cx_out 466; depth 51 → 794 (seed 4).
- `qf21_n15`: cx_in 0 → cx_out 241; depth 53 → 384 (seed 3).
- `bigadder_n18`: cx_in 0 → cx_out 217; depth 4 → 297 (seed 12).
- `knn_n25`: cx_in 0 → cx_out 126; depth 15 → 241 (seed 10).

## Large set note (topology constraint)
- With only a **27-qubit** topology available, circuits with **>27 qubits** are skipped (tested=0). Example: `bwt_n177` has no compiled output under `heavyhex_27` (tested=0, skipped=16).

## Evidence artifacts
- `results/drop01_manifest.txt` (environment + sha256 list)
- `results/drop01_summary.csv` (row-per-probe table)
- `results/drop01_evidence_bundle_20260109_212654.tar.gz` (portable bundle)
