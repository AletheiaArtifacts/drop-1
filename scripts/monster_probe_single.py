#!/usr/bin/env python3
import argparse, json, gc, time
from pathlib import Path

def parse_seeds(s: str):
    s = s.strip()
    if "-" in s and "," not in s:
        a,b = s.split("-",1)
        return list(range(int(a), int(b)+1))
    return [int(x) for x in s.split(",") if x.strip()]

def load_yaml(path: Path):
    import yaml
    return yaml.safe_load(path.read_text(encoding="utf-8"))

def sha256_file(p: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def metrics(qc):
    ops = qc.count_ops()
    return int(ops.get("cx", 0)), int(qc.depth())

def pick_baseline(cfg: dict, name: str):
    bls = (cfg.get("baselines") or [])
    for b in bls:
        if b.get("name") == name:
            return b
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--circuit", required=True, help="Path relative to repo root, e.g. vendor/qasmbench/medium/bwt_n21/bwt_n21.qasm")
    ap.add_argument("--seeds", default="0-15")
    ap.add_argument("--opt", type=int, default=3)
    ap.add_argument("--layout", default="auto", help="auto | none | sabre")
    ap.add_argument("--routing", default="auto", help="auto | none | sabre | stochastic | lookahead")
    ap.add_argument("--baseline", default="", help="Optional baseline name from configs/baselines.yaml (baselines: list). Overrides opt/layout/routing/basis/topology.")
    ap.add_argument("--out", required=True, help="Output JSON path")
    args = ap.parse_args()

    root = Path(__file__).resolve().parents[1]
    cfg_all = load_yaml(root / "configs/baselines.yaml")
    base_cfg = cfg_all["qiskit"]
    target_basis = base_cfg.get("target_basis", ["cx","rz","sx","x"])
    coupling_file = root / base_cfg.get("coupling_map_file", "configs/topology/heavyhex_27.json")
    coupling_sha = sha256_file(coupling_file) if coupling_file.exists() else None

    # Optional baseline override (from baselines: list)
    if args.baseline:
        bl = pick_baseline(cfg_all, args.baseline)
        if not bl:
            raise SystemExit(f"Unknown --baseline '{args.baseline}'. Check configs/baselines.yaml baselines: names.")
        if bl.get("opt_level") is not None:
            args.opt = int(bl["opt_level"])
        if bl.get("layout") is not None:
            args.layout = str(bl["layout"])
        if bl.get("routing") is not None:
            args.routing = str(bl["routing"])
        if bl.get("basis_gates"):
            target_basis = list(bl["basis_gates"])
        if bl.get("coupling_map"):
            coupling_file = root / str(bl["coupling_map"])
        coupling_sha = sha256_file(coupling_file) if coupling_file.exists() else None

    seeds = parse_seeds(args.seeds)

    # Method menus (kept small on purpose)
    if args.layout == "auto":
        layouts = [None, "sabre"]
    elif args.layout == "none":
        layouts = [None]
    else:
        layouts = [args.layout]

    if args.routing == "auto":
        routings = [None, "sabre", "stochastic", "lookahead"]
    elif args.routing == "none":
        routings = [None]
    else:
        routings = [args.routing]

    import qiskit
    from qiskit import QuantumCircuit
    from qiskit.transpiler import CouplingMap
    from qiskit import transpile

    cm_data = json.loads(coupling_file.read_text(encoding="utf-8"))
    coupling_map = CouplingMap(cm_data.get("coupling_map", [])) if cm_data.get("coupling_map") else None

    circ_rel = args.circuit
    qasm_path = root / circ_rel

    print(f"START {circ_rel} | qiskit={getattr(qiskit,'__version__','?')} | seeds={seeds[0]}..{seeds[-1]} | opt={args.opt}", flush=True)

    qc_in = QuantumCircuit.from_qasm_file(str(qasm_path))
    cx_in, d_in = metrics(qc_in)
    print(f"INPUT cx={cx_in} depth={d_in}", flush=True)

    best = None
    tested = 0
    skipped = 0
    t0 = time.time()

    for layout in layouts:
        for routing in routings:
            for seed in seeds:
                try:
                    qc_out = transpile(
                        qc_in,
                        basis_gates=target_basis,
                        coupling_map=coupling_map,
                        optimization_level=int(args.opt),
                        seed_transpiler=int(seed),
                        layout_method=layout,
                        routing_method=routing,
                    )
                    cx_out, d_out = metrics(qc_out)
                    tested += 1

                    key = (cx_out, d_out, seed)
                    if best is None or key < (best["cx_out"], best["depth_out"], best["seed"]):
                        best = {"cx_out": int(cx_out), "depth_out": int(d_out), "seed": int(seed), "layout": layout, "routing": routing}

                    # aggressively free memory
                    del qc_out
                    gc.collect()

                except Exception:
                    skipped += 1
                    gc.collect()
                    continue

    dt = time.time() - t0

    out = {
        "circuit": circ_rel,
        "qiskit_version": getattr(qiskit,"__version__","UNKNOWN"),
        "baseline": (args.baseline or None),
        "target_basis": target_basis,
        "coupling_map_file": str(coupling_file),
        "coupling_map_sha256": coupling_sha,
        "opt_level": int(args.opt),
        "seeds": seeds,
        "layouts": layouts,
        "routings": routings,
        "input": {"cx": int(cx_in), "depth": int(d_in)},
        "best": best,
        "tested": int(tested),
        "skipped": int(skipped),
        "elapsed_sec": float(dt),
    }

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=2, sort_keys=True), encoding="utf-8")

    if best:
        print(f"BEST cx_out={best['cx_out']} depth_out={best['depth_out']} seed={best['seed']} layout={best['layout']} routing={best['routing']}", flush=True)
    else:
        print("BEST none (all failed)", flush=True)

    print(f"WROTE {args.out} | tested={tested} skipped={skipped} elapsed={dt:.1f}s", flush=True)

if __name__ == "__main__":
    main()
