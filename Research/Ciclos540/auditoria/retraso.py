"""Repetir la decisión a partir del MP4 y evaluar sensibilidad al inicio de la grabación."""

import csv, json
import numpy as np
from sensor534 import read
from zonas542 import sample
from grupos544 import root
from rutas544 import HERE
from analisis544 import measure
from lector544 import cuts
from decision544 import choose
from sellar544 import verify

verify()
with (HERE / "Comparacion544.csv").open() as f:
    sel = [
        (i, float(r["tiempo544"]))
        for i, r in enumerate(csv.DictReader(f))
        if r["corte"] == "corto" and r["tiempo544"]
    ]
m = json.loads(str(np.load(HERE / "Examen544.npz")["meta"]))
a = []
meta = []
for i, t in sel:
    r = m[i]
    s = r["seed"]
    original = json.loads((root(s) / f"meta/{s}.json").read_text())[i % 9]
    h = round(original["start"] * 30)
    raw, f, times = read(
        root(s) / "clips" / (r["key"] + ".mp4"),
        h - round(30 * r["pre"]),
        h + round(30 * r["post"]),
    )
    for n in (0, 3, 6):
        v = np.r_[np.zeros(n, int), np.arange(len(f))]
        x, b, _ = sample([raw[k] for k in v], f[v], np.arange(len(v)) / 30)
        b.update(pre=b["onset"], post=(len(v) - 1) / 30 - b["onset"])
        a.append(x)
        meta.append(b)
d = measure(np.stack(a), meta)[0]
limits = cuts()
out = []
for j, (i, t) in enumerate(sel):
    for n in (0, 3, 6):
        q = 3 * j + n // 3
        pred, why = choose(d[q], limits)
        out.append(
            dict(
                row=i,
                extra=n,
                original=t,
                t90=round(pred, 5) if np.isfinite(pred) else None,
                reason=why,
                deltaOnset=round(meta[q]["onset"] - n / 30 - m[i]["onset"], 5),
            )
        )
for k in (0, 3, 6):
    print(k, [r["t90"] for r in out if r["extra"] == k])
(HERE / "auditoria/Retirada.json").write_text(
    json.dumps(out, indent=2, ensure_ascii=False) + "\n"
)
