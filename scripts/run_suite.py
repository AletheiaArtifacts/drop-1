"""Run the benchmark suite (baseline runner).

- Loads configs/suite.yaml and configs/baselines.yaml
- Discovers circuits under vendor/qasmbench/{small,medium,...}
- Runs baselines via scripts/monster_probe_single.py (subprocess, same venv)
- Writes per-circuit JSON artifacts into results/runs/<run_id>/<baseline>/<relpath>.json
- Writes a summary CSV + manifest.txt into the run folder
"""

import argparse
import csv
import json
import subprocess
import sys
import time
from pathlib import Path
from fnmatch import fnmatch

def load_yaml(path: Path) -> dict:
    import yaml
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}

def sha256_file(p: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def matches_any(rel: str, patterns) -> bool:
    for pat in patterns or []:
        if fnmatch(rel, pat) or fnmatch(Path(rel).name, pat):
            return True
    return False

def discover_qasm(repo_root: Path, vendor_path: str, include_dirs, allowlist, denylist):
    base = repo_root / vendor_path
    found = []
    for d in include_dirs:
        p = base / d
        if not p.exists():
            continue
        for q in p.rglob("*.qasm"):
            rel = q.relative_to(repo_root).as_posix()
            if rel.endswith("_transpiled.qasm"):
                continue
            if allowlist and not matches_any(rel, allowlist):
                continue
            if denylist and matches_any(rel, denylist):
                continue
            found.append(rel)
    return sorted(found)

def safe_json_out(run_dir: Path, baseline: str, circuit_rel: str) -> Path:
    rel = Path(circuit_rel)
    # keep folder structure under baseline, but swap .qasm -> .json
    return run_dir / baseline / rel.parent / (rel.stem + ".json")

def run_probe(repo_root: Path, baseline: str, circuit_rel: str, seeds_arg: str, out_json: Path):
    out_json.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, str(repo_root / "scripts/monster_probe_single.py"),
        "--baseline", baseline,
        "--circuit", circuit_rel,
        "--seeds", seeds_arg,
        "--out", str(out_json),
    ]
    return subprocess.run(cmd, cwd=str(repo_root), capture_output=True, text=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/suite.yaml", help="Suite YAML config path")
    ap.add_argument("--baselines", default="configs/baselines.yaml", help="Baselines YAML config path")
    ap.add_argument("--seeds", default="", help="Override seeds, e.g. 0-15 or 0,1,2 (else uses suite.yaml)")
    ap.add_argument("--dry_run", action="store_true", help="Discover + print plan only (no execution)")
    args = ap.parse_args()

    repo_root = Path(__file__).resolve().parents[1]

    suite_cfg = load_yaml(repo_root / args.config)
    base_cfg = load_yaml(repo_root / args.baselines)

    suite = suite_cfg.get("suite", {}) or {}
    run = suite_cfg.get("run", {}) or {}

    suite_name = suite.get("name", "suite")
    vendor_path = suite.get("vendor_path", "vendor/qasmbench")
    include_dirs = suite.get("include_dirs", ["medium"])
    allowlist = suite.get("allowlist", []) or []
    denylist = suite.get("denylist", []) or []

    # Determine seeds arg
    if args.seeds:
        seeds_arg = args.seeds
    else:
        seeds_list = run.get("seeds", [0])
        # If YAML provides a list of ints, turn into CSV string
        seeds_arg = ",".join(str(int(x)) for x in seeds_list)

    out_base = Path(run.get("output_dir", "results/runs"))
    run_id = time.strftime("%Y%m%d_%H%M%S")
    run_dir = repo_root / out_base / f"{suite_name}_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)

    # Baseline names (from baselines: list)
    baselines = base_cfg.get("baselines", []) or []
    baseline_names = [b.get("name") for b in baselines if b.get("name")]

    # Pin info from qiskit: block
    qiskit_block = base_cfg.get("qiskit", {}) or {}
    coupling_rel = qiskit_block.get("coupling_map_file", "configs/topology/heavyhex_27.json")
    coupling_file = repo_root / coupling_rel
    coupling_sha = sha256_file(coupling_file) if coupling_file.exists() else None

    circuits = discover_qasm(repo_root, vendor_path, include_dirs, allowlist, denylist)

    print(f"SUITE: {suite_name}")
    print(f"RUN_DIR: {run_dir.relative_to(repo_root)}")
    print(f"CIRCUITS: {len(circuits)} | include_dirs={include_dirs}")
    print(f"BASELINES: {baseline_names}")
    print(f"SEEDS: {seeds_arg}")
    print(f"TOPOLOGY: {coupling_rel} | sha256={coupling_sha}")

    if args.dry_run:
        for rel in circuits[:20]:
            print("PLAN:", rel)
        if len(circuits) > 20:
            print(f"... ({len(circuits)-20} more)")
        return

    # Run
    rows = []
    failures = 0

    for circuit_rel in circuits:
        for bname in baseline_names:
            out_json = safe_json_out(run_dir, bname, circuit_rel)
            r = run_probe(repo_root, bname, circuit_rel, seeds_arg, out_json)

            if r.returncode != 0:
                failures += 1
                # log stderr/stdout into a sibling .err file
                err_path = out_json.with_suffix(".err.txt")
                err_path.write_text(
                    f"CMD: baseline={bname} circuit={circuit_rel}\n\nSTDOUT:\n{r.stdout}\n\nSTDERR:\n{r.stderr}\n",
                    encoding="utf-8",
                )
                continue

            data = json.loads(out_json.read_text(encoding="utf-8"))
            best = data.get("best") or {}
            inp = (data.get("input") or {})
            cx_in = inp.get("cx")
            d_in = inp.get("depth")
            cx_out = best.get("cx_out")
            d_out = best.get("depth_out")

            # Multipliers (guard divide by zero)
            cx_mult = (cx_out / cx_in) if (cx_in not in (None, 0) and cx_out is not None) else None
            d_mult = (d_out / d_in) if (d_in not in (None, 0) and d_out is not None) else None

            rows.append({
                "baseline": bname,
                "probe_json": out_json.relative_to(repo_root).as_posix(),
                "circuit": data.get("circuit"),
                "tested": data.get("tested"),
                "skipped": data.get("skipped"),
                "cx_in": cx_in,
                "depth_in": d_in,
                "cx_out": cx_out,
                "depth_out": d_out,
                "seed_best": best.get("seed"),
                "layout": best.get("layout"),
                "routing": best.get("routing"),
                "cx_mult": cx_mult,
                "depth_mult": d_mult,
                "elapsed_sec": data.get("elapsed_sec"),
                "qiskit_version": data.get("qiskit_version"),
                "coupling_map_sha256": data.get("coupling_map_sha256"),
            })

    # Write summary.csv
    summary_csv = run_dir / "summary.csv"
    fieldnames = [
        "baseline","probe_json","circuit","tested","skipped",
        "cx_in","depth_in","cx_out","depth_out","seed_best","layout","routing",
        "cx_mult","depth_mult","elapsed_sec","qiskit_version","coupling_map_sha256"
    ]
    with summary_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in rows:
            w.writerow(row)

    # Write manifest.txt
    manifest = run_dir / "manifest.txt"
    import platform
    manifest.write_text(
        "\n".join([
            f"suite_name: {suite_name}",
            f"run_id: {run_id}",
            f"python: {sys.version.split()[0]}",
            f"platform: {platform.platform()}",
            f"config_suite: {args.config}",
            f"config_baselines: {args.baselines}",
            f"vendor_path: {vendor_path}",
            f"include_dirs: {include_dirs}",
            f"allowlist: {allowlist}",
            f"denylist: {denylist}",
            f"seeds: {seeds_arg}",
            f"topology_file: {coupling_rel}",
            f"topology_sha256: {coupling_sha}",
            f"baselines: {baseline_names}",
            f"circuits_count: {len(circuits)}",
            f"rows_written: {len(rows)}",
            f"failures: {failures}",
            f"summary_csv: {summary_csv.relative_to(repo_root).as_posix()}",
        ]) + "\n",
        encoding="utf-8",
    )

    print(f"DONE ✅ rows={len(rows)} failures={failures}")
    print(f"WROTE {summary_csv.relative_to(repo_root)}")
    print(f"WROTE {manifest.relative_to(repo_root)}")

if __name__ == "__main__":
    main()
