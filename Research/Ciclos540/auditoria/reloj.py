"""Análisis exploratorio sobre las mismas emisiones. La constante es el origen de regresión de la red."""

from rutas544 import HERE
import csv, json, numpy as np

with (HERE / "Comparacion544.csv").open() as f:
    rows = list(csv.DictReader(f))
out = {}
for k in ("corto", "1", "2", "3", "5"):
    d = [r for r in rows if r["corte"] == k and r["tiempo544"] and r["visible"] == "1"]
    if not d:
        continue
    y = np.array([float(r["T90"]) for r in d])
    t = np.array([float(r["tiempo544"]) for r in d])
    out[k] = dict(
        n=len(y),
        reference=[y.min(), y.max()],
        output=[t.min(), t.max()],
        mae=np.abs(t - y).mean(),
        mae125=np.abs(1.25 - y).mean(),
        hits125=int((np.abs(1.25 - y) < 0.5).sum()),
        bias=(t - y).mean(),
    )
(HERE / "auditoria/Reloj.json").write_text(json.dumps(out, indent=2) + "\n")
print(out)
