"""Extensión posterior al examen de 588. Detectar si la respuesta proviene del propio anillo."""

import json
import sys

import numpy as np

from banco584 import HERE, WORK
from evaluar588 import audit


def veto(luz, brillo):
    # Contrastar la respuesta cromática corregida con el movimiento de los testigos en
    # intensidad. Si un testigo se oscurece por sí solo, el centro parece aclararse.
    def blocks(arr):
        z = arr[:, 1:].astype(float).reshape(len(arr), 20, 5, 2).mean(2)
        return z - z.mean(1, keepdims=True)

    chrom = blocks(luz[:, :, 1:3])
    witness = blocks(brillo[:, :, 2:])
    corrected = blocks(brillo[:, :, :2])

    def dot(x, y):
        return np.sum(x * y, 1)

    den = np.maximum(dot(chrom, chrom), 1e-9)
    slope = -dot(chrom, witness) / den
    corr = -dot(chrom, witness) / np.sqrt(den * np.maximum(dot(witness, witness), 1e-9))
    direct = abs(dot(chrom, corrected + witness) / den)
    contaminated = (slope > 0.55) & (corr > 0.70) & (direct < 0.35)
    return contaminated.all(1), slope.min(1), corr.min(1), direct.max(1)


def apply(name):
    with np.load(WORK / f"{name}_x.npz") as f:
        stop, s, c, d = veto(f["luz"], f["brillo"])
    z = {**np.load(WORK / f"{name}_base.npz"), **np.load(WORK / f"{name}_decision.npz")}
    before = z["c588"]
    after = np.where(stop, np.nan, before)
    np.savez(
        WORK / f"{name}_veto.npz",
        c588b=after,
        origenAnillo=stop,
        pendiente=s,
        correlacion=c,
        aporte=d,
    )
    rows = json.loads((WORK / f"{name}_y.json").read_text())
    m = audit(rows, z)
    change = audit(
        rows,
        {
            **z,
            "c588": after,
            "motivo": np.where(stop, "posible contaminación común", z["motivo"]),
        },
    )
    return {
        **{k: v for k, v in m.items() if k not in ["rechazos", "modelos"]},
        **{k: m["modelos"][k] for k in ("c582", "c588")},
        "c588b": change["modelos"]["c588"],
    }


if __name__ == "__main__":
    groups = {name: apply(name) for name in sys.argv[1:]}
    for name, v in groups.items():
        print(
            name,
            *[
                (
                    v[k]["bandas"]["todos"]["aciertos"],
                    v[k]["fp"],
                    v[k]["nuevos"],
                    v[k]["anticipa"],
                )
                for k in ["c582", "c588", "c588b"]
            ],
            v["c588b"]["tipos"],
        )
    if "retoB" in groups:
        (HERE / "Replica588B.json").write_text(
            json.dumps(groups, indent=2, allow_nan=False) + "\n"
        )
