"""Política de laboratorio que solo consume mediciones de un video."""

import json

import numpy as np

from banco348 import HERE


def configuration():
    return json.loads((HERE / "Confianza351.json").read_text())


def supported(x):
    return bool(
        x["valid"]
        and x["snr"] >= 3
        and x["fraction"] >= 0.5
        and x["clip"] < 0.5
        and x["conflict"] < 5
        and x["support"] >= 0.5
    )


def vector(o, n):
    b, t = o["t"], n["t"]
    return np.array(
        [
            b,
            t,
            t - b,
            abs(t - b),
            max(0, 3.0 - b),
            max(0, b - 6.0),
            np.log1p(n["amplitude"]),
            np.log1p(n["snr"]),
            n["clip"],
            n["conflict"],
            n["tail"],
            n["spread"],
            n["disp"],
            n["error"],
            abs(n["pareada"] - n["fisica"]),
            n["score"],
        ],
        float,
    )


def weight(o, n, model):
    if not o or not supported(n):
        return 0.0
    if o["side"] == 0 or o["side"] != (1 if n["t"] >= 8 else -1):
        return 0.0
    if model.get("fixed") is not None:
        return float(model["fixed"])
    x = np.clip((vector(o, n) - model["avg"]) / model["sd"], -2.5, 2.5)
    return float(np.clip(np.r_[1.0, x] @ model["theta"], 0, 1))


def evidence(n):
    return float(
        n["minScore"]
        - n["disp"]
        - 0.75 * n["error"]
        - 0.5 * abs(n["pareada"] - n["fisica"])
    )


def eligible(n):
    return (
        supported(n)
        and n["disp"] < 0.48
        and n["error"] < 0.75
        and abs(n["t"] - 8) > 0.50
        and n["snr"] >= 5.0
    )


def decision(o, n, cfg):
    # Se conserva la marca histórica para penalizar anticipaciones heredadas.
    # El resultado corregido es retrospectivo y solo se entrega al disponer de todo el video.
    alpha = weight(o, n, cfg["model"])
    q = evidence(n)
    guarded = None
    if o:
        if (
            o["side"] not in (-1, 0, 1)
            or not np.isfinite(o["t"])
            or (o["side"] != 0 and (1 if o["t"] >= 8 else -1) != o["side"])
        ):
            raise ValueError("Decisión 334R incompatible")
        t = o["t"] + alpha * (n["t"] - o["t"])
        guarded = {"t": float(t), "side": o["side"], "at": o["at"]}
        if o["side"] != 0 and (1 if t >= 8 else -1) != o["side"]:
            raise ValueError("Cambió el lado protegido")
    if not 0 <= n["t"] <= 9.875 or not np.isfinite(q):
        raise ValueError("Reloj no válido")
    candidate = {"t": n["t"], "side": 1 if n["t"] >= 8 else -1, "at": n["start"] + 9.9}
    wide = guarded if o else (candidate if eligible(n) and q > cfg["open"] else None)
    narrow = guarded if supported(n) and q >= cfg["veto"] else None
    return {"base": o, "mezcla": guarded, "filtro": narrow, "amplio": wide}, alpha, q


def integrate(z, p):
    scalars = {
        **{k: v for k, v in z.items() if v.ndim == 1},
        **{k: v for k, v in p.items() if v.ndim == 1},
    }
    return [
        {k: float(a[i]) for k, a in scalars.items()} for i in range(len(z["valid"]))
    ]


def prior(r):
    if not r["base_t"]:
        return None
    return {
        k: float(r["base_" + k]) if k != "side" else int(r["base_side"])
        for k in ("side", "at", "t")
    }
