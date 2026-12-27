"""Materializar las decisiones sin cargar ninguna referencia de examen."""

import sys

import numpy as np
from criterio573 import criteria as anterior
from criterio574 import criteria as referencia

from decision579 import combine, decide
from observacion576 import WORK


def load(name):
    with np.load(WORK / f"{name}_x.npz") as f:
        x = f["x"]
        tail = f["largo"]
    p = np.load(WORK / f"{name}_574.npy")
    a = anterior(x, p)
    b = referencia(x, p)
    rows = {
        "c573": a["candidate"],
        "c573g": np.where(b["improvement"] > 0.35, a["candidate"], np.nan),
        "c574": b["candidate"],
        "motivo574": b["reason"],
        "c578": np.load(WORK / f"{name}_fis.npy"),
    }
    decisions = []
    for i, n in enumerate(("8", "10")):
        with np.load(WORK / f"{name}_{i}experto.npz") as f:
            q = dict(f)
        r, s = [np.load(WORK / f"{name}_577_{j}.npy") for j in (i, i + 2)]
        d = decide(np.concatenate([r, s], axis=1), q, bool(i))
        decisions.append(d)
        rows.update(
            {
                k + n: v
                for k, v in {
                    "red": d["neural"],
                    "motivo": d["reason"],
                    "rechazos": d["failures"],
                    "ajuste": q["d"],
                    "indice": d["rank"],
                    "limite": d["level"],
                    "base": r[:, :, 8].mean(1),
                    "adaptada": s[:, :, 8].mean(1),
                    "neuronal": d["d"],
                    "dispersion": d["sd"],
                    "quieta": q["static"],
                    "gradiente": q["significance"],
                    "bosque": q["score"],
                    "ventaja": q["tail"],
                }.items()
            }
        )
    first, second = decisions
    rows["c579"] = first["time"]
    rows["solo10"] = second["time"]
    same = np.all(tail[:, :81] == x, (1, 2)) & np.isfinite(tail).all((1, 2))
    rows["c580"], rows["confirmacion"] = combine(first, second, same)
    return rows


if __name__ == "__main__":
    for name in sys.argv[1:]:
        np.savez(WORK / f"{name}_decisiones.npz", **load(name))
