"""Transformaciones comunes al lote y al lector de una toma."""

import json

import numpy as np

from banco344 import SETS
from tejido343 import GRID, HERE, B, features, fit_light, load, predicted, realign


def records(tag):
    if tag == "archivo":
        return json.loads((B.parent / "ciclos336/manifiesto.json").read_text())
    return [
        r
        for seed in SETS[tag]
        for r in json.loads((B / f"meta/{seed}.json").read_text())
    ]


def prepare(a, coef):
    gain = predicted(a, coef)
    clean, s = features(a, gain)
    direct, v = features(a, gain, False)
    shaft = a["w"][:, 3:6]
    ext = a["w"][:, :3]
    disagreement = np.abs((ext[:, 1] - ext[:, 0]) - (shaft[:, 1] - shaft[:, 0]))
    support = float((a["q"][:, 3] >= 2).mean())
    return {
        "x": clean,
        "x0": direct,
        "gr": s,
        "gr0": v,
        "gain": gain,
        "ext": ext,
        "shaft": shaft,
        "start": a["start"],
        "support": support,
        "conflict": float(np.median(disagreement)),
    }


def blinded(rows):
    return [load(B / "fotos" / (r["key"] + ".json"), r["sha"]) for r in rows]


def false_reference(a):
    # Contrafactual negativo. Cambiar solo las mediciones de fondo, manteniendo el pulpejo
    # y la falange intactos. El signo opuesto al de 340 empeora una sobrecorrección.
    z = dict(a)
    w = a["w"].copy()
    w[:, :3] += (1 - np.exp(-np.maximum(GRID - 0.3, 0) / 2))[:, None] * np.array(
        [1.0, 8.0, 11.0]
    )
    w[:, 6:9] = a["q"][:, :1] * (w[:, :3] - w[:, 3:6])
    # Conservar exactamente la ponderación de soporte original de cada testigo.
    scale = np.divide(
        w[:, 9:12],
        a["w"][:, :3],
        out=np.ones_like(w[:, 9:12]),
        where=abs(a["w"][:, :3]) > 1e-6,
    )
    w[:, 9:12] = scale * w[:, :3]
    z["w"] = w
    return z


def arrays(obs, coef, stress=False):
    template = prepare(next(a for a in obs if a), coef)
    empty = {k: np.zeros_like(v) for k, v in template.items()}
    vals = [
        prepare(false_reference(a) if stress else a, coef) if a else empty for a in obs
    ]
    return dict(
        valid=np.array([a is not None for a in obs]),
        **{k: np.array([d[k] for d in vals], dtype="f") for k in template},
    )


def lights(r, start):
    return np.stack(
        [realign(t, start - r["start"]) for t in np.array(r["lightRGB"]).T], -1
    )


def labels(rows, z):
    # Las etiquetas se adjuntan después de extraer las entradas. T90 relativo al inicio detectado.
    delta = z["start"] - np.array([r["start"] for r in rows])
    return {
        "truth": np.array([r["T"] if r["T"] else -1 for r in rows])
        - delta * (np.array([r["T"] is not None for r in rows])),
        "stop": np.array([r["case"] == "detenida" for r in rows]),
        "deficit": np.array(
            [realign(r["latent"], d) for r, d in zip(rows, delta, strict=True)]
        ),
        "ideal": np.array(
            [realign(r["ideal"], d) for r, d in zip(rows, delta, strict=True)]
        ),
    }


def train_inputs(tag):
    assert tag in ("ajuste", "cal")
    rows = records(tag)
    obs = blinded(rows)
    if tag == "ajuste":
        usable = [(a, r) for a, r in zip(obs, rows, strict=True) if a]
        coef = fit_light(
            [a for a, r in usable], [lights(r, a["start"]) for a, r in usable]
        )
        (HERE / "Luz342.json").write_text(json.dumps(coef.tolist(), indent=2) + "\n")
    else:
        coef = np.array(json.loads((HERE / "Luz342.json").read_text()))
    z = arrays(obs, coef)
    with (B / f"{tag}.npz").open("wb") as file:
        np.savez(file, **z, **labels(rows, z))
    print(tag, len(rows), z["valid"].sum(), flush=True)


if __name__ == "__main__":
    for name in ("ajuste", "cal"):
        train_inputs(name)
