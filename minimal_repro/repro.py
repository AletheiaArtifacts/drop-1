import json
from pathlib import Path
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import CouplingMap

qasm = Path("minimal_repro/repro.qasm")
topo = Path("configs/topology/heavyhex_27.json")

data = json.loads(topo.read_text(encoding="utf-8"))
edges = data.get("coupling_map") or data.get("coupling") or data.get("edges")
cm = CouplingMap(edges)

qc = QuantumCircuit.from_qasm_file(str(qasm))

def stats(c):
    ops = c.count_ops()
    return int(ops.get("cx", 0)), int(c.depth())

rows = []
for s in range(64):
    out = transpile(
        qc,
        optimization_level=1,
        coupling_map=cm,
        layout_method="sabre",
        routing_method="sabre",
        seed_transpiler=s,
    )
    cx, depth = stats(out)
    rows.append((s, cx, depth))

min_cx = min(r[1] for r in rows)
min_cx_rows = [r for r in rows if r[1] == min_cx]

best_depth = min(min_cx_rows, key=lambda r: r[2])
worst_depth = max(min_cx_rows, key=lambda r: r[2])

print("min_cx =", min_cx)
print("best_depth_among_min_cx =", best_depth)
print("worst_depth_among_min_cx =", worst_depth)
print("depth_ratio_worst/best =", worst_depth[2] / max(1, best_depth[2]))
