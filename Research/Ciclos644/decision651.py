"""Combinar dos criterios de suficiencia y modular la corrección temporal por toma."""

import numpy as np

from decision648 import decide, evidence

MODES = ("641S", "648D", "648S", "651J", "651T", "651V", "651F", "651P")


def combine(f, h, k, d, previous, base, alt, j, ok):
    r = decide(h, k, d, previous, base, alt, j, ok)
    # Ambos criterios usan el mismo reloj para una admisión nueva.
    unison = np.where(np.isfinite(r["648D"]), r["648D"], r["648S"])
    if np.any(
        np.isfinite(r["648D"]) & np.isfinite(r["648S"]) & (r["648D"] != r["648S"])
    ):
        raise ValueError("Relojes incompatibles")
    # El aporte del reloj 647 se ajusta a las estimaciones de la
    # transferencia local y la intensidad de la luz cerca del cruce.
    camera = np.clip((f["camPower"] - 0.004) / 0.020, 0, 1)
    light = np.clip((np.abs(f["envNear"]) - 0.055) / 0.16, 0, 1)
    alpha = 0.12 + 0.75 * np.maximum(camera, light)
    time = j["t"]
    adjust = ok & np.isfinite(base) & (time > 0) & (time <= 8) & np.isfinite(alpha)

    def context(current):
        return np.where(adjust, base + alpha * np.clip(time - base, -0.4, 0.4), current)

    adaptive = context(unison)
    # Una omisión de S sobre una cifra preexistente de 641S en la
    # variante V equivale a un veto explícito de recuperación incompleta.
    suspect = np.isfinite(base) & np.isnan(r["648V"])
    reviewed = np.where(suspect, np.nan, adaptive)
    # En los cruces tempranos hay al menos 5,5 s para verificar la cola.
    # Se pide una señal fuerte en fase y en la comparación aprendida.
    strong = 0.2 * (j["score"] + j["rival"] + k["score"] + d["score"] - d["mixed"])
    early = (
        ok
        & np.isnan(base)
        & np.isnan(previous)
        & (time > 0)
        & (time < 4.5)
        & (d["t"] > 0)
        & (np.abs(d["t"] - time) < 0.25)
        & (np.abs(h["t"] - time) < 0.45)
        & (k["minT"] > 0)
        & (k["maxT"] < 5)
        & (k["dt"] < 0.25)
        & (k["maxPost"] < 0.10)
        & (k["maxDef"] < 0.1)
        & (k["maxRest"] < 0.10)
        & (k["peak"] < 0.08)
        & (h["peak"] < 0.5)
        & (k["worst"] > 0)
        & (d["score"] > 1)
        & (d["mixed"] < -1.5)
        & (d["vote"] > 0.3)
        & (d["u"] > 0)
        & (d["c"] > 0)
        & (j["vote"] > 8)
        & (strong > 4.4)
    )
    date = (time + d["t"]) * 0.5
    return {
        "641S": base,
        "648D": r["648D"],
        "648S": r["648S"],
        "651J": unison,
        "651T": adaptive,
        "651V": reviewed,
        "651F": np.where(early, date, adaptive),
        "651P": np.where(early, date, context(r["648S"])),
    }


def candidates(a, f, g, h, k, spatial):
    return combine(f, h, k, *evidence(a, f, g, h, k, spatial))
