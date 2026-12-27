"""Una decisión por toma. Los metadatos del simulador no son entradas."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from fusion632 import compute, features
from selector630 import _walk

HERE = Path(__file__).resolve().parent
FIELDS = (
    "t",
    "dt",
    "sigma",
    "score",
    "worst",
    "mixed",
    "mixedU",
    "late",
    "post8",
    "maxPost",
    "at8",
    "low8",
    "slope",
    "slopeU",
    "rest",
    "maxRest",
    "remain",
    "maxDef",
    "watch",
    "tail",
    "peak",
    "change",
    "orth",
    "strength",
    "disagreement",
    "closure",
    "sensor",
    "phaseU",
    "minTime",
    "maxTime",
    "cos",
)


def describe(a, f, g, h):
    prev, supported = features(a, f, g)
    if any(np.shape(h[k]) != supported.shape for k in (*FIELDS, "ok")):
        raise ValueError("Evidencia de otras tomas")
    if np.asarray(h["ok"]).dtype.kind != "b":
        raise ValueError("Validez del reloj inválida")
    t, c, u, good = compute(a, f, g)
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        # Misma combinación previa a las puertas de decisión de 633.
        wt = np.clip(0.8 - 0.5 * g["dt"] - 0.3 * abs(t - g["t"]), 0.3, 0.8)
        prior = prev[:, 66] + wt * (t - prev[:, 66])
        # Dos aproximaciones al cruce. El eje temporal se mantiene sin
        # truncar a 8 s, incluyendo su incertidumbre cerca del límite.
        ht = h["t"]
        delta = ht - prior
        linear = 8 - (h["at8"] - 0.9) / np.clip(h["slope"], 0.012, 0.25)
        linear = linear.clip(6.0, 10.0)
        z = prior + 0.48 * np.clip(delta, -0.65, 0.65)
        x = np.column_stack(
            (
                prev,
                t,
                c,
                prior,
                *(h[k] for k in FIELDS),
                z,
                delta,
                abs(delta),
                linear,
                linear - ht,
                ht - g["t"],
                ht - f["t"],
                ht - a["est"],
                h["remain"] - h["rest"],
                h["rest"] - g["rest"],
                h["remain"] - a["prior"],
                h["mixed"] - g["mixed"],
                h["score"] - g["score"],
                h["watch"] - h["tail"],
                h["rest"] - f["rest"],
                h["late"] - g["late"],
                h["at8"] - h["low8"],
                h["orth"] - h["change"],
                h["sigma"] - g["sigma"],
                abs(ht - g["t"]),
                abs(ht - f["t"]),
                abs(h["remain"] - h["rest"]),
                abs(h["remain"] - g["remain"]),
                abs(h["rest"] - g["rest"]),
                abs(h["remain"] - a["prior"]),
                abs(g["rest"] - f["rest"]),
            )
        )
    valid = supported & good & h["ok"] & np.isfinite(x).all(1)
    return x, z, valid, prior, c, u


@lru_cache(None)
def parameters():
    data = json.loads((HERE / "Pesos639.json").read_bytes())
    if data["version"] != 639 or tuple(data["fields"]) != FIELDS:
        raise ValueError("Esquema incorrecto de estimación residual")

    def tree(group):
        return (
            float(group["base"]),
            int(group["depth"]),
            *(np.asarray(group[k], dtype=np.int32) for k in ("root", "feat", "l", "r")),
            np.asarray(group["cut"]),
        )

    return tuple(map(tree, data["trees"])), tuple(
        np.asarray(data[k]) for k in ("med", "scale", "vote")
    )


def fuse(a, f, g, h):
    x, z, valid, prior, c, u = describe(a, f, g, h)
    logits, delta, mix, paired = (np.full(len(valid), np.nan) for _ in range(4))
    trees, (mu, scale, w) = parameters()
    if len(mu) != x.shape[1]:
        raise ValueError("Número de variables inesperado")
    use = np.flatnonzero(valid)
    for i in range(0, len(use), 512):
        idx = use[i : i + 512]
        block = x[idx]
        logits[idx], delta[idx], mix[idx] = [_walk(block, t) for t in trees]
        paired[idx] = np.clip((block - mu) / scale, -4, 4) @ w
    return {
        "t": z + delta.clip(-0.38, 0.38),
        "score": logits,
        "mixed": mix,
        "vote": paired,
        "prior": prior,
        "c": c,
        "u": u,
        "valid": valid,
    }
