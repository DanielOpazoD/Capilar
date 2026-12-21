"""Sensibilidad descriptiva del modelo físico. El resto del lector no cambia."""

from rutas228 import ROOT, T, read, write
from datos186 import transform
from senal231 import optical, apply
from metricas233 import auc
import numpy as np


def evaluate():
    model = read(ROOT / "Modelo231.json")
    raw = model["model"]["raw"]
    result = {}
    for k in ("173", "deriva", "estres"):
        rows = {r["key"]: r for r in read(ROOT / f"N{k}.json")}
        with np.load(T / f"previo{k}.npz") as f:
            x = transform(f["atlas"])
            v = [rows[i] for i in f["keys"].tolist()]
        t = np.array([r["proposal"] for r in v])
        y = np.array([r["T"] is not None for r in v])

        def score(inp, w):
            return apply(optical(inp, t, w), raw)

        z = score(x, model["w"])
        np.testing.assert_allclose(z, [r["checks232"][0] for r in v], atol=1e-4)

        def remove(i, j):
            temp = x.copy()
            temp[:, :, i:j] = 0
            return score(temp, model["w"])

        vals = {
            "normal": z,
            "sinCorreccion": score(x, 0.0),
            "sinFalange": remove(7, 14),
            "sinHalo": remove(0, 7),
            "sinAmbos": remove(0, 14),
        }
        result[k] = {
            name: dict(
                auc=auc(vv, y),
                positive=int(y.sum()),
                controls=int((~y).sum()),
                detected=int(((vv > 0) & y).sum()),
                false=int(((vv > 0) & ~y).sum()),
            )
            for name, vv in vals.items()
        }
    return result


if __name__ == "__main__":
    z = evaluate()
    write(ROOT / "Sensibilidad.json", z)
    print(z)
