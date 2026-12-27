"""Decisión retrospectiva sobre una sola toma. Los relojes parten de la retirada."""

import numpy as np
from perfil656 import FIELDS

import color660
import fusion662

MODES = ("657P", "662T", "663E", "663C", "663P", "663S", "663R", "663A", "663L")


def candidates(a, f, g, h, k, s, u, r, v, c):
    history = fusion662.evidence(a, f, g, h, k, s, u, r)
    d, j, m = history[:3]
    w = fusion662.compute(f, g, h, d, k, j, u, r, m, v, c)
    return combine(*history, h, k, u, r, v, c, w)


def combine(d, j, m, prev, b641, old, prior, ok, h, k, u, r, v, c, w):
    valid = ok & m["valid"] & w["valid"]
    before = np.isfinite(prior)
    t = w["t"]
    usable = valid & (t > 0) & (t <= 8)
    # No se recupera una decisión retirada en una revisión previa.
    free = usable & np.isnan(prior) & np.isnan(prev) & np.isnan(old) & np.isnan(b641)
    clock = 0.50 * t + 0.30 * m["t"] + 0.20 * d["t"]
    compatible = (
        free
        & (clock > 0)
        & (clock <= 8)
        & (t > 0.2)
        & (t < 7.8)
        & (k["minT"] > 0)
        & (k["maxT"] < 8)
        & (u["minT"] > 0)
        & (u["maxT"] < 8)
        & (d["t"] > 0)
        & (d["t"] < 7.85)
        & (abs(t - d["t"]) < 0.32)
        & (abs(t - u["t"]) < 0.37)
        & (abs(t - j["t"]) < 0.29)
        & (abs(t - k["t"]) < 0.39)
        & (abs(t - h["t"]) < 0.50)
        & (u["peak"] < 0.35)
        & (k["peak"] < 0.38)
        & (u["maxPost"] < 0.25)
        & (k["maxPost"] < 0.28)
        & (d["score"] > 0)
        & (m["score"] > 0.4)
        & (j["score"] > 0.4)
        & (u["score"] > 0.3)
        & (k["score"] > 0)
        & (d["mixed"] < -0.7)
    )
    # Las dos redes ópticas deben preferir el tejido. El contraste frente
    # a una recuperación limitada se comprueba independientemente del reloj.
    safe = (
        compatible
        & (v["tissueMin"] > 0)
        & (v["postMax"] < 0.35)
        & (v["tMax"] < 8)
        & (abs(v["t"] - t) < 0.55)
        & (v["relative"] > 0)
        & (v["full"] > 0)
        & (w["score"] > 0)
        & (w["rival"] > 0)
    )
    score = 0.55 * w["score"] + 0.25 * w["hard"] + 0.20 * w["rival"]
    support = (
        safe
        & (v["tissueMin"] > 6)
        & (v["relativeMin"] > 0)
        & (w["vote"] > 0)
        & (v["onsetPeak"] < 0.24)
    )
    orth = r[:, FIELDS.index("orthExcess")]
    end = c[:, color660.FIELDS.index("hybrid_end")]
    # Una sombra se puede descartar con un margen enorme y aun así
    # persistir una detención enmascarada. Exigir entonces mejor cierre.
    aligned = support & (orth < 0.08) & (end < 0.02) & (score > 2)
    moderate = support & (v["tissueMin"] < 16) & (orth < 0.10) & (score > 2.05)
    clear = support & (end < 0.015) & (orth < 0.12) & (score > 2.6)
    corroborated = support & (orth < 0.055) & (score > 3.1)
    extension = support & (orth < 0.16) & (v["tissueMin"] < 16) & (score > 2.85)
    # Ponderación acotada para los casos que ya tenían fecha.
    dated = np.where(
        usable & before, prior + 0.55 * np.clip(t - prior, -0.4, 0.4), prior
    )
    partial = (w["score"] < -1.2) & (w["rival"] < -1.2)
    reflection = v["tissueMax"] < -2
    reviewed = np.where(valid & before & (partial | reflection), np.nan, dated)
    return {
        "657P": prior,
        "662T": dated,
        "663E": np.where(moderate & (end < 0.03), clock, prior),
        "663C": np.where(aligned, clock, dated),
        "663P": np.where(moderate, clock, dated),
        "663S": np.where(corroborated, clock, dated),
        "663R": np.where(aligned | clear, clock, reviewed),
        "663A": np.where(moderate | aligned | extension, clock, reviewed),
        "663L": np.where(
            moderate | aligned | extension | corroborated | clear, clock, reviewed
        ),
    }
