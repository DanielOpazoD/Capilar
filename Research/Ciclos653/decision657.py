"""Acuerdo de los relojes y revisión del color en una sola captura."""

import decision648
import numpy as np

import fusion656
from perfil656 import FIELDS

MODES = ("648S", "656T", "657C", "657S", "657R", "657L", "657P", "657A")


def combine(base, previous, b641, ok, d, h, k, j, alt, u, m, r):
    # Las correcciones respetan la ventana del reloj, aun si el vídeo es más largo.
    time = m["t"]
    usable = ok & m["valid"] & np.isfinite(time) & (time > 0) & (time <= 8)
    before = np.isfinite(base)
    date = np.where(
        usable & before & (u["fixedEnd"] < 0.055),
        base + 0.40 * np.clip(time - base, -0.4, 0.4),
        base,
    )
    # Una decisión retirada en el paso 636 → 641S sigue retirada.
    consistent = (
        usable
        & np.isnan(base)
        & np.isnan(previous)
        & np.isnan(b641)
        & (d["t"] > 0)
        & (d["t"] < 7.8)
        & (time < 7.8)
        & (u["minT"] > 0)
        & (u["maxT"] < 8)
        & (k["minT"] > 0)
        & (k["maxT"] < 8)
        & (u["maxPost"] < 0.25)
        & (k["maxPost"] < 0.25)
        & (abs(k["t"] - time) < 0.4)
        & (abs(d["t"] - time) < 0.32)
        & (abs(h["t"] - time) < 0.52)
        & (j["score"] > 0)
        & (d["score"] > 0)
        & (d["mixed"] < 0)
        & (m["score"] > 0)
        & (m["rival"] > 0)
        & (u["score"] > 0)
        & (u["peak"] < 0.2)
        & (k["peak"] < 0.25)
    )
    strong = (
        consistent
        & (d["vote"] > 0)
        & (u["maxRest"] < 0.13)
        & (k["maxRest"] < 0.13)
        & (u["dt"] < 0.3)
        & (k["dt"] < 0.3)
        & (m["vote"] > 0)
        & (j["vote"] > 0)
    )
    clock = 0.48 * time + 0.3 * d["t"] + 0.22 * j["t"]
    strong &= (j["t"] > 0) & (j["t"] < 8)
    # Probamos por separado un margen general y uno condicionado a que el
    # vector cromático termine alineado con la dirección inicial.
    aligned = (r[:, FIELDS.index("orthExcess")] < 0.04) & (u["fixedEnd"] < 0.085)
    support = (
        (k["score"] > 3.5)
        & (m["rival"] > 2.2)
        & (j["score"] > 1.5)
        & (d["mixed"] < -1.5)
    )
    high = strong & (m["score"] > 4.2)
    stable = strong & (m["score"] > 3.9)
    physical = strong & support & aligned & (m["score"] > 2.95)
    independent = (
        strong
        & support
        & (m["score"] > 3.45)
        & (r[:, FIELDS.index("orthExcess")] < 0.35)
    )
    suspect = (
        usable & before & (m["score"] < -1.55) & (u["peak"] > 0.6) & (m["rival"] < -1)
    )
    # Otra prueba exige simultáneamente evidencia del contraste y acuerdo
    # entre generaciones, sin el rescate basado solo en la alineación.
    corroborated = (
        independent
        & (m["score"] > 3.55)
        & (m["rival"] > 3.1)
        & (j["score"] > 2.5)
        & (k["score"] > 4.0)
        & (u["score"] > 4.0)
        & (u["fixedEnd"] < 0.078)
        & (u["peak"] < 0.10)
    )
    reviewed = np.where(suspect, np.nan, date)
    return {
        "648S": base,
        "656T": date,
        "657C": np.where(high, clock, date),
        "657S": np.where(stable, clock, date),
        "657R": np.where(stable | physical, clock, reviewed),
        "657L": np.where(stable | independent | physical, clock, reviewed),
        "657P": np.where(physical, clock, date),
        "657A": np.where(corroborated, clock, reviewed),
    }


def candidates(a, f, g, h, k, s, u, r):
    d, previous, b641, alt, j, ok = decision648.evidence(a, f, g, h, k, s)
    base = decision648.decide(h, k, d, previous, b641, alt, j, ok)["648S"]
    m = fusion656.compute(f, g, h, d, k, j, u, r)
    return combine(base, previous, b641, ok, d, h, k, j, alt, u, m, r)
