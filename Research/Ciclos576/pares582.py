"""Tras abrir la réplica, agrupar por familia y causa. No genera decisiones."""

import json

import numpy as np

from observacion576 import HERE, WORK


def audit():
    rows = json.loads((WORK / "relieve_y.json").read_text())
    groups = {}
    for j, r in enumerate(rows):
        groups.setdefault(r["grupo"], {})[r["causa"]] = j
    z = {
        **np.load(WORK / "relieve_decisiones.npz"),
        **np.load(WORK / "relieve_segunda.npz"),
    }
    x = np.load(WORK / "relieve_x.npz")["largo"].astype(float)
    j = np.array([v["original"] for v in groups.values()])
    out = {}
    for method in ["c574", "c580", "c582"]:
        y = z[method]
        original = np.isfinite(y[j])
        metrics = {}
        for name in ("relieve", "deriva", "aditiva", "plana"):
            k = np.array([v[name] for v in groups.values()])
            same = (x[j] == x[k]).all((1, 2))
            assert np.allclose(y[j[same]], y[k[same]], equal_nan=True, atol=0.0002)
            a = np.isfinite(y[k])
            both = a & original
            delta = abs(y[j[both]] - y[k[both]])
            diff = x[j] - x[k]
            # Canales observados independientes de las correcciones y de los índices de decisión.
            chromatic = np.sqrt(np.mean(diff[:, :, :16] ** 2, (1, 2)))
            texture = np.sqrt(np.mean(diff[:, :, 40] ** 2, 1))

            def med(v):
                return float(np.median(v)) if len(v) else None

            metrics[name] = {
                "cifras": int(a.sum()),
                "originales": int(original.sum()),
                "ambos": int(both.sum()),
                "paresIdenticos": int(same.sum()),
                "emitidosIdenticos": int((same & a).sum()),
                "distanciasMenores01": int((delta < 0.1).sum()),
                "medianaDiferenciaSegundos": med(delta),
                "rmsColorMediano": med(chromatic[a]),
                "rmsTexturaMediana": med(texture[a]),
            }
        out[method] = metrics
    return out


if __name__ == "__main__":
    data = audit()
    (HERE / "Pares582.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )
    print(data["c582"])
