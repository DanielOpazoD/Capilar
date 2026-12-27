"""Una exposición por toma. Ningún umbral depende de la réplica, luz o etiqueta."""

import decision636
import numpy as np

from decision640 import check, quality
from fusion639 import fuse

MODES = ("636", "639T", "640V", "641S", "641M", "641A", "641G")


def combine(previous, clock, f, g, h, d):
    valid = quality(clock, h, d)
    dated, reviewed = check(previous, valid, h, d)
    # No se permite readmitir una medición vetada por la misma regla.
    new = ~np.isfinite(previous) & valid
    t = d["t"]
    eligible = (
        new
        & (t > 0)
        & (t < 7.85)
        & (d["prior"] > 0)
        & (d["prior"] < 8)
        & (h["minTime"] > 0)
        & (h["maxTime"] <= 8)
    )
    stable = (
        eligible
        & (h["maxPost"] < 0.15)
        & (h["maxRest"] < 0.1)
        & (h["maxDef"] < 0.1)
        & (h["peak"] < 0.2)
        & (abs(t - h["t"]) < 0.25)
        & (abs(g["t"] - f["t"]) < 0.3)
        & (abs(t - g["t"]) < 0.25)
        & (g["worst"] > 1)
        & (f["worst"] > 1)
    )
    supported = (
        stable
        & (h["worst"] > 1.5)
        & (d["score"] > 4.5)
        & (d["mixed"] < -4)
        & (d["vote"] > 3)
        & (d["c"] > 3.5)
        & (d["u"] > 2.5)
    )
    stronger = (
        supported
        & (d["c"] > 4)
        & (d["u"] > 3)
        & (h["worst"] > 2)
        & (h["maxPost"] < 0.1)
        & (h["maxRest"] < 0.09)
    )
    strict = (
        stronger
        & (d["score"] > 5)
        & (h["peak"] < 0.1)
        & (h["worst"] > 2.5)
        & (g["worst"] > 2.5)
    )
    # Vía alternativa en la que se requiere una cola muy cercana al
    # reposo tanto en fase como en el contraste tisular reconstruido.
    complete = (
        eligible
        & (h["worst"] > 2.6)
        & (h["tail"] < 0.1)
        & (h["peak"] < 0.12)
        & (h["maxDef"] < 0.035)
        & (h["maxRest"] < 0.025)
        & (h["maxPost"] < 0.05)
        & (abs(h["t"] - t) < 0.18)
        & (abs(g["t"] - t) < 0.2)
        & (d["vote"] > 1)
        & (d["score"] > 1)
        & (d["mixed"] < -2)
        & (d["c"] > 0)
        & (d["u"] > 0)
    )
    return {
        "636": previous,
        "639T": dated,
        "640V": reviewed,
        "641S": np.where(strict, t, reviewed),
        "641M": np.where(stronger, t, reviewed),
        "641A": np.where(supported, t, reviewed),
        "641G": np.where(supported | complete, t, reviewed),
    }


def candidates(a, f, g, h):
    previous = decision636.read(a, f, g, "636")
    return combine(previous, a["clock"], f, g, h, fuse(a, f, g, h))
