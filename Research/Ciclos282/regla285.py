"""Confirmación y ubicación temporal se evalúan por separado."""

import numpy as np
from regla250 import measures
from sesgo283 import permitted, monotone


def clocks(m, v, d, z):
    a = m["a"]
    t = a["t"]
    cross, early, late, avg, scale, median, width, shape, full, core, near = z.T
    votes = np.column_stack([median, shape, full, m["dt"], avg])
    center = np.median(votes, 1).clip(-0.32, 0.32)
    direction = early - late
    # Si ambas señales parecen adelantadas o tardías, se permite una
    # corrección mayor solo en la dirección del error común pronosticado.
    refine = np.where(center * direction > 0, center, 0.35 * center)
    # La corrección de nivel es una comprobación independiente del reloj propuesto.
    shift = np.column_stack(
        [
            np.zeros(len(t)),
            v["prior"] - t,
            center,
            refine,
            0.5 * refine,
            0.5 * (refine + m["dt"]),
            0.5 * (refine + shape),
            0.5 * (refine + (v["prior"] - t)),
        ]
    )
    return t[:, None] + shift


def assess(m, v, n, d, z, rule):
    a = m["a"]
    t = a["t"]
    cross, early, late, avg, scale, median, width, shape, full, core, near = z.T
    q = measures(a)
    date = clocks(m, v, d, z)[:, rule["clock"]]
    held = n["prob"][:, -6:].mean(1)
    conf = n["net"][:, 4]
    risk = n["risk"][:, 1]
    level = v["hyp"][:, 0]
    free = v["hyp"][:, 3]
    alt = v["hyp"][:, [1, 2, 4, 5]].min(1)
    worst = np.maximum(abs(date - d["first"]), abs(date - d["last"]))
    clean = d["adjust"]
    iso = monotone(d["corrected"], n["sigma"])
    previous = a["from256"]
    # Testigos de la falange y cuadrantes registrados. Los dos requieren evidencia local.
    higher = (
        permitted(a)
        & (q[:, 0] > 2.5)
        & (q[:, 1] > 1.8)
        & (a["rg"][:, 5] > rule["light"])
        & (a["optical"][:, 5] > 0.15)
        & (a["optical"][:, 6] >= 0.5)
    )
    backed = (
        (a["from262"] | higher)
        & (conf > rule["conf"])
        & (cross > rule["cross"])
        & (q[:, 3] > 0.3)
    )
    support = {
        "256": previous,
        "doble": previous & a["from262"],
        "regional": higher,
        "mixta": previous | backed,
        "amplia": backed,
    }[rule["policy"]]
    # Escala en segundos para calibración. El desacuerdo pequeño no anula la incertidumbre.
    sigma = (0.5 * scale + 0.5 * width / 3.2).clip(0.10, 0.65)
    tests = {
        "veto anterior": ~a["veto"],
        "seguimiento insuficiente": a["available"].astype(bool),
        "fuera del especialista lento": (a["late"] > 0.8)
        & (t >= 5.85)
        & (date >= 5.85)
        & (date < 8),
        "respaldo regional insuficiente": support,
        "incertidumbre de tiempo": (sigma < rule["uncertainty"])
        & (early + late < 0.46),
        "cruce inestable": (worst < rule["span"])
        & (d["last"] - d["first"] < 0.75)
        & (d["rise"] > 0.03),
        "color final incierto": (d["stable"] < 0.09)
        & (v["support"] < 0.115)
        & (v["sensitivity"] < 0.06),
        "cambio sin confirmar al corregir nivel": (clean[:, 2] < rule["ceiling"])
        & (abs(clean[:, 1] - date) < rule["span"])
        & (clean[:, 1] - clean[:, 0] < 0.75),
        "persistencia insuficiente": (iso[:, 1] > 0.025)
        & (abs(iso[:, 0] - date) < rule["span"]),
        "detención o continuación tardía": (alt > rule["margin"])
        & (abs(level - free) < 1.25),
        "respaldo neuronal insuficiente": (held > 0.60)
        & (risk < 0.14)
        & (n["net"][:, 3] > 0.70)
        & (conf > 0.5)
        & (cross > 0.90),
    }
    old = a["admitted"].astype(bool)
    accepted = old | np.logical_and.reduce(list(tests.values()))
    when = np.where(old, t, date)
    evidence = np.column_stack(
        [
            t,
            date,
            sigma,
            cross,
            early,
            late,
            conf,
            held,
            d["first"],
            d["last"],
            d["common"],
            d["spread"],
            d["stable"],
            d["rise"],
            v["support"],
            alt,
            v["optical"],
            v["neural"],
            n["net"][:, 1],
            a["rg"][:, 5],
            near,
            clean,
            iso,
        ]
    )
    if not np.isfinite(evidence).all() or not np.isfinite(when).all():
        raise ValueError("Señales no finitas")
    return accepted, when, tests, evidence


def bounds(t, sigma, settings):
    radius = sigma * settings["multiplier"]
    return np.maximum(0, t - radius), np.minimum(9.9, t + radius)


def calibrate(t, y, sigma, hands, keep):
    # Máximo por mano para evitar tratar repeticiones de una escena como independientes.
    r = np.abs(t - y) / sigma
    values = np.array([r[(hands == h) & keep].max() for h in np.unique(hands[keep])])
    rank = int(np.ceil(0.9 * (len(values) + 1)))
    if rank > len(values) or not np.isfinite(values).all():
        raise ValueError("Calibración insuficiente")
    return dict(
        hands=len(values),
        videos=int(keep.sum()),
        rank=rank,
        multiplier=float(np.sort(values)[rank - 1]),
        nominal=0.9,
    )


def intervals(t, sigma, settings):
    lo, hi = bounds(t, sigma, settings["late"])
    u, v = bounds(t, np.ones_like(t), settings["other"])
    return np.where(t >= 5.75, lo, u), np.where(t >= 5.75, hi, v)
