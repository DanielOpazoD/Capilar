"""Aplicar el motor por cierres a archivos no usados en calibración."""

import numpy as np
from confirmar211 import decide, combined, CLOSE
from secuencia211 import predict
from rutas210 import T, ROOT, read
from hazard200 import infer_hazard
from datos186 import transform
from atlas181 import detail


def run(raw, start):
    x = transform(detail(raw))
    seq = predict(x)
    hz = infer_hazard(x)
    evidence = combined(seq, hz)
    rule = read(ROOT / "Confirmacion.json")
    records = [
        dict(profile=True, curve211=z.tolist(), start211=float(t))
        for z, t in zip(evidence, start, strict=True)
    ]
    for k, flex in [("variable", True), ("fixed", False)]:
        idx, dates = decide(seq, hz, rule[k]["bound"], flex)
        for r, j, d, t in zip(records, idx, dates, start, strict=True):
            r[k] = (
                None
                if j < 0
                else dict(onset=float(t), at=float(t + CLOSE[j]), t90=float(d))
            )
    return records


def process():
    # Acotar a la muestra indicada antes de la generación de predicciones.
    records = []
    for folder, seed, n in [
        ("banco/173/prueba", 11300001, 48),
        ("banco/173/testigo", 11300101, 48),
        ("banco/deriva/reto", 11400001, 48),
        ("banco/estres/reto", 11500001, 96),
        ("frontera/reto", 11600001, 64),
    ]:
        for offset in range(0, n, 1 if n == 64 else 3):
            records.extend(read(T / f"{folder}/{seed + offset}.json"))
    assert len(records) == 896
    out = {}
    raw = []
    starts = []
    keys = []
    for r in records:
        k = r["key"]
        with np.load(T / "registro" / f"{k}.npz") as f:
            assert f["sha"].item() == r["sha"]
            if not f["ok"].item():
                out[k] = dict(profile=False, variable=None, fixed=None)
            else:
                raw.append(f["raw"])
                starts.append(f["start"].item())
                keys.append(k)
    for i in range(0, len(keys), 64):
        batch = run(np.stack(raw[i : i + 64]), starts[i : i + 64])
        out.update(dict(zip(keys[i : i + 64], batch, strict=True)))
    assert len(out) == 896
    return [
        dict(key=r["key"], seed=r["seed"], start=r["start"], T=r["T"], **out[r["key"]])
        for r in records
    ]
