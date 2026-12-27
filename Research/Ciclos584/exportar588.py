"""Para el análisis de 588B se documentan también las dos réplicas adicionales."""

import csv
import json

import numpy as np

from banco584 import HERE, WORK
from evaluar588 import val
from pruebas587 import BANKS


def export():
    with (HERE / "Comparacion588.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        names = [
            "c582",
            "c588",
            "c588b",
            "motivo",
            "origenAnillo",
            "pendiente",
            "correlacion",
            "aporte",
            "sigma",
        ]
        w.writerow(
            ["banco", "fase", "id", "familia", "causa", "t90_programado", *names]
        )
        for i, name in enumerate(BANKS + ["retoB", "solapeB"]):
            rows = json.loads((WORK / f"{name}_y.json").read_text())
            z = {
                **np.load(WORK / f"{name}_base.npz"),
                **np.load(WORK / f"{name}_decision.npz"),
            }
            if i >= 2:
                z.update(dict(np.load(WORK / f"{name}_veto.npz")))
            for j, r in enumerate(rows):
                phase = (
                    "ajuste"
                    if i < 2
                    else ("réplica 588B" if name.endswith("B") else "prueba 588")
                )
                w.writerow(
                    [
                        name,
                        phase,
                        r["id"],
                        r["grupo"],
                        r["caso"],
                        r["verdad"],
                        *[val(z[k][j]) if k in z else "" for k in names],
                    ]
                )


if __name__ == "__main__":
    export()
