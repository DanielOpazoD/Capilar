"""Contrastar modos de selección por mano, exclusivamente en control y ajuste."""

import numpy as np
from capas66 import save

from bancos75 import HERE  # isort: skip
from base74 import DEV

from predecir75 import cached


def inputs(x, d):
    # Desviaciones en segundos respecto a la mezcla. No se usa la etiqueta
    # de banda ni se presupone cuál de los tiempos tiene la razón.
    y = d["t"]
    return np.clip(
        np.array(
            [
                1.0,
                (y - 5) / 3,
                (d["general"] - y) * 3,
                (x["t"] - y) * 2,
                (d["slow"] - y) * 2,
                (d["fail"] - 0.45) * 3,
                (d["remain"] - 0.05) * 25,
                (d["low"] - 0.025) * 25,
                (d["probability"] - 0.75) * 4,
                d["spread"] * 2 - 0.5,
                (d["optics"]["chrom"] - 0.06) * 4.0,
                *d["weights"][:3],
            ]
        ),
        -1.5,
        1.5,
    )


def corrected(x, d, beta):
    z = float(inputs(x, d) @ np.array(beta))
    return d["t"] + float(np.clip(z, -0.35, 0.35))


def train(rows):
    # Ajuste robusto con penalización cuadrática, manteniendo como prior
    # la lectura de los expertos sin corrección de segundo nivel.
    a = np.stack([inputs(r["x"], r["d"]) for r in rows])
    target = np.array(
        [
            r["T"]
            + (r["event"] or {}).get("onset", r["start"])
            - r["q"]["start"]
            - r["d"]["t"]
            for r in rows
        ]
    )
    weight = np.array([1.0 if r["d"]["vote"] > 1.5 else 0.4 for r in rows])
    beta = np.zeros(a.shape[1])
    for _ in range(20):
        w = weight * 0.3 / np.maximum(0.30, np.abs(target - a @ beta))
        beta = np.linalg.solve(
            a.T @ (w[:, None] * a) + 20 * np.eye(a.shape[1]), a.T @ (w * target)
        )
    return beta.tolist()


def candidates(r, beta):
    d, x, q = r["d"], r["x"], r["q"]
    dt = q["start"] - (r["event"] or {}).get("onset", r["start"])
    estimates = dict(
        previous=x["t"],
        mixed=d["t"],
        general=d["general"],
        top=d["clock"][d["selected"]],
        safest=d["clock"][int(np.argmin(d["error"]))],
        corrected=corrected(x, d, beta),
    )
    if r["event"]:
        o = r["event"]
        estimates["previous"] = o["t90"] + o["onset"] - q["start"]
        for k in ("mixed", "general", "corrected"):
            estimates["half_" + k] = 0.5 * (estimates[k] + estimates["previous"])
    return {k: v + dt for k, v in estimates.items()}


def main():
    rows = [r for g in DEV for r in cached(g) if r["d"] and r["T"] is not None]
    labels = {seed: i % 5 for i, seed in enumerate(sorted({r["seed"] for r in rows}))}
    # No separar los dos cruces de una misma mano.
    folds = [train([r for r in rows if labels[r["seed"]] != j]) for j in range(5)]
    for r in rows:
        r["candidates"] = candidates(r, folds[labels[r["seed"]]])
    result = {}
    for name, s in [
        ("all", rows),
        ("high", [r for r in rows if r["d"]["vote"] > 2]),
        ("old", [r for r in rows if r["event"]]),
        ("slow", [r for r in rows if r["event"] and r["T"] >= 6]),
        ("short", [r for r in rows if r["event"] and r["T"] < 6]),
    ]:
        if not s:
            continue
        result[name] = {}
        for key in sorted(set.intersection(*(set(r["candidates"]) for r in s))):
            delta = np.array([r["candidates"][key] - r["T"] for r in s])
            result[name][key] = dict(
                n=len(s),
                mae=float(np.mean(abs(delta))),
                bias=float(np.mean(delta)),
                hits=int((abs(delta) < 0.5).sum()),
            )
        print(
            name,
            len(s),
            {k: (round(v["mae"], 3), v["hits"]) for k, v in result[name].items()},
        )
    save(
        HERE / "Desarrollo.json",
        dict(sources=DEV, folds=5, beta=train(rows), results=result),
    )


if __name__ == "__main__":
    main()
