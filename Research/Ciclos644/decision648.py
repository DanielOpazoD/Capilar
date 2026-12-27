"""Trasladar la comparación de pares a una decisión sobre una sola toma."""

import decision636
import decision641
import numpy as np
from decision640 import quality
from fusion639 import fuse

import alternativa646
import fusion647

MODES = ("641S", "646A", "647T", "648C", "648S", "648V", "648A", "648D")


def evidence(a, f, g, h, k, spatial):
    d = fuse(a, f, g, h)
    prev = decision636.read(a, f, g, "636")
    base = decision641.combine(prev, a["clock"], f, g, h, d)["641S"]
    alt = alternativa646.from_decisions(a, f, g, h, d, prev, base)
    j = fusion647.compute(f, g, h, d, k, spatial)
    ok = (
        quality(a["clock"], h, d)
        & j["valid"]
        & np.isfinite(j["t"])
        & np.isfinite(alt["confianza"])
    )
    return d, prev, base, alt, j, ok


def decide(h, k, d, prev, base, alt, j, ok):
    before = np.isfinite(base)
    t = j["t"]
    # Corregir cifras comparables con una influencia limitada. Un reloj
    # que se sale por arriba de la ventana no convierte 8 s en un evento.
    dated = np.where(
        ok & before & (t > 0) & (t <= 8),
        base + 0.45 * np.clip(t - base, -0.4, 0.4),
        base,
    )
    delta = d["t"] - t
    compatible = (
        ok
        & np.isnan(prev)
        & np.isnan(base)
        & (t > 0)
        & (t < 7.85)
        & (d["t"] > 0)
        & (d["t"] < 7.85)
        & (k["minT"] > 0)
        & (k["maxT"] < 8)
        & (k["maxPost"] < 0.22)
        & (abs(k["t"] - t) < 0.35)
        & (abs(h["t"] - t) < 0.45)
        & (abs(delta) < 0.25)
        & (k["dt"] < 0.25)
        & (d["score"] > 0)
        & (d["mixed"] < -0.75)
        & (d["vote"] > 0.35)
        & (d["c"] > -0.2)
        & (d["u"] > -0.2)
        & (j["vote"] > 0)
        & (k["peak"] < 0.13)
        & (k["maxRest"] < 0.11)
        & (k["maxDef"] < 0.10)
        & (k["worst"] > 0.3)
        & (h["peak"] < 0.45)
    )
    # Margen sin unidades, no una probabilidad. Si el cruce es tardío
    # hay menos información para descartar un déficit residual.
    margin = (
        0.2 * (j["score"] + j["rival"] + k["score"] + d["score"] - d["mixed"])
        + 0.25 * j["vote"]
        + 0.25 * alt["confianza"]
        - 0.8 * np.clip(t - 4, 0, 1)
    )
    strict = (
        compatible
        & (margin > 8.6)
        & (k["peak"] < 0.04)
        & (j["score"] > 2)
        & (h["peak"] < 0.25)
    )
    stable = compatible & (margin > 8.2)
    broad = compatible & (margin > 7.8)
    # Comparar el margen conjunto con pedir evidencia fuerte en cada juez.
    separate = (
        compatible
        & (k["peak"] < 0.06)
        & (k["maxRest"] < 0.08)
        & (j["score"] > 3.8)
        & (j["rival"] > 3.8)
        & (alt["confianza"] > 3.8)
        & (k["worst"] > 2)
        & (k["dt"] < 0.22)
    )
    suspect = (
        ok
        & before
        & (k["score"] < -3)
        & (k["peak"] > 0.85)
        & (k["gap"] > 0.07)
        & (k["mix"] > 1)
        & (j["score"] < -0.5)
        & (j["vote"] < -1)
    )
    reviewed = np.where(suspect, np.nan, dated)
    clock = (d["t"] + t) * 0.5
    return {
        "641S": base,
        "646A": np.where(alt["amplia"], alt["t"], base),
        "647T": dated,
        "648C": np.where(strict, clock, dated),
        "648S": np.where(stable, clock, dated),
        "648V": np.where(stable, clock, reviewed),
        "648A": np.where(broad, clock, reviewed),
        "648D": np.where(separate, clock, dated),
    }


def candidates(a, f, g, h, k, spatial):
    return decide(h, k, *evidence(a, f, g, h, k, spatial))
