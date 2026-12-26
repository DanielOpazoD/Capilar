"""Decisiones por toma a partir de relojes temporales y evidencia cromática."""

import decision628
import numpy as np
from fusion625 import estimate

import selector630
from fusion632 import compute

MODES = ("629", "630T", "630S", "632T", "633R", "633C", "633A", "633B")


def candidates(a, f, g):
    base = decision628.read(a, f, "629")
    prev = selector630.read(a, f, "630T")
    small = selector630.read(a, f, "630S")
    t, confidence, u, valid = compute(a, f, g)
    d, score = estimate(a, f)
    # Un reloj espectral impreciso pesa menos. La corrección no recorta
    # los tiempos a 8 s cuando la evidencia queda fuera de ventana.
    weight = np.clip(0.8 - 0.5 * g["dt"] - 0.3 * abs(t - g["t"]), 0.30, 0.8)
    earlier = np.where(np.isfinite(prev), prev, np.where(np.isfinite(small), small, d))
    answer = earlier + weight * (t - earlier)
    old = np.isfinite(base)
    in_range = (answer > 0) & (answer <= 8)
    dated = np.where(in_range, answer, base)
    ok = valid & np.isfinite(confidence) & np.isfinite(u) & np.isfinite(answer)
    ok &= np.isfinite(score) & np.isfinite(d) & np.isfinite(a["clock"])
    # Revisión de falsas prolongaciones y de posibles finales prematuros.
    veto = (confidence < -0.7) | (u < -0.75)
    veto |= (u < -0.4) & (d >= 7.5) & (f["late"] > 0)
    veto |= (g["late"] > 0) & (g["t"] > 7.85) & (g["worst"] < 0)
    keep = old & ~veto
    # Para recuperar una abstención deben concordar el anillo, el tejido
    # reconstruido por la red previa y las tres nuevas réplicas.
    stable = (
        ~old
        & np.isnan(a["b"])
        & in_range
        & (answer < 7.85)
        & (d > 0)
        & (d <= 8)
        & (t > 0)
        & (t < 7.8)
        & (g["t"] < 7.85)
        & (a["prior"] > 0)
        & (a["prior"] < 0.1)
        & (f["remain"] > 0)
        & (f["remain"] < 0.1)
        & (g["maxDef"] < 0.1)
        & (g["maxRest"] < 0.1)
        & (abs(t - g["t"]) < 0.18)
        & (f["worst"] > 1)
        & (g["worst"] > 1)
    )
    corroborated = stable & (score > 1.6) & (u > 2.0) & (confidence > 4.2)
    spectral = stable & (g["worst"] > 2.8) & (u > 1) & (confidence > 3.8)
    conservative = stable & (u > 3) & (score > 1.9) & (confidence > 4.6)
    # Alternativa prudente con un desplazamiento acotado de los tiempos
    # ya admitidos. El total de casos comunes es pequeño con deriva intensa.
    limited = np.where(old, base + (dated - base).clip(-0.05, 0.05) * 0.50, dated)
    strict = conservative & (u > 3.5) & (confidence > 4.8) & (g["worst"] > 2.5)
    return {
        "629": base,
        "630T": prev,
        "630S": small,
        "632T": np.where(ok & old, dated, np.nan),
        "633R": np.where(ok & (keep | strict), limited, np.nan),
        "633C": np.where(ok & (keep | conservative), dated, np.nan),
        "633A": np.where(ok & (keep | corroborated), dated, np.nan),
        "633B": np.where(ok & (keep | corroborated | spectral), dated, np.nan),
    }


def read(a, f, g, mode):
    if mode not in MODES:
        raise ValueError("Lector desconocido")
    if mode == "629":
        return decision628.read(a, f, mode)
    if mode in selector630.MODES:
        return selector630.read(a, f, mode)
    return candidates(a, f, g)[mode]
