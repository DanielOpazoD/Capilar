"""Comparar con los mismos tres sensores, variando solo la decisión de medir."""

import numpy as np


def net(p):
    # Cuatro réplicas en cada brazo. Estos índices no están calibrados como probabilidades clínicas.
    score = np.sqrt(p[:, :, 0] * p[:, :, 10])
    estimate = p[:, :, 8]
    return {
        "support": score.mean(1),
        "weak": score.min(1),
        "clock": estimate.mean(1),
        "sd": estimate.std(1),
        "uncertainty": p[:, :, 9].mean(1),
        "at8": p[:, :, 11].mean(1),
        "at10": p[:, :, 12].mean(1),
    }


def gates(q):
    bright = (
        (q["relativeBrightness"] > 0.02)
        & (q["peakBrightness"] < 1.45)
        & (q["opticalRatio"] < 0.21)
    )
    agree = (q["agreement"] < 0.19) & (q["disAB"] < 0.68) & (q["ratioAB"] > 0.88)
    amplitude = (q["centerRatio"] > 0.86) & (q["maxRatio"] < 1.24)
    quality = (
        (q["valid"])
        & (q["tissue"] > 0.012)
        & (q["sigAB"] > 11)
        & (q["relError"] < 0.10)
        & (q["lateral"] < 0.145)
    )
    tail = (
        (q["activeMargin"] > 3)
        & (q["independent"] > 1.65)
        & (q["last"] < 0.097)
        & (q["crossAB"] < 8.25)
        & (q["margin0"] > 1)
    )
    limit = (
        (q["t"] + 1.8 * q["sigma"] < 8)
        & (q["dual"] + q["pairSigma"] < 8)
        & (q["sigma"] < 0.26)
    )
    return quality, amplitude, agree, tail, limit, bright


def reference(q, p):
    out = {"fisica": np.where(q["ok"], q["t"], np.nan)}
    quality, amp, agree, tail, limit, bright = gates(q)
    clock = 0.7 * q["t"] + 0.3 * q["dual"]
    out["c587"] = np.where(quality & amp & agree & tail & limit & bright, clock, np.nan)
    for i, key in enumerate(["rgb", "una", "dos", "espacio"]):
        v = net(p[:, i])
        # El control de la cámara se basa exclusivamente en el RGB, incluso si se pierde una luz.
        valid = [q["rgb_ok"], q["one_ok"], q["valid"], q["valid"]][i]
        ok = valid & (v["support"] > 0.8) & (v["clock"] > 0) & (v["clock"] <= 8)
        out[key] = np.where(ok, v["clock"], np.nan)
        out[key + "Indice"] = v["support"]
    return out
