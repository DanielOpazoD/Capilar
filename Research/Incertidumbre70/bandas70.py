"""Cuantiles conformales por mano, separados de la regla de decisión."""

from collections import defaultdict
from math import ceil

import numpy as np

AXES = ("d", "g", "t")
FLOOR = {"d": 0.003, "g": 0.05, "t": 0.05}


def components(s):
    """Mediana del reloj, media de los cuantiles de color, dispersión entre modelos."""
    r = {}
    for k in AXES:
        v = np.asarray(s[k])
        if v.shape != (3, 3) or not np.isfinite(v).all() or (np.diff(v, axis=1) < 0).any():
            raise ValueError("Cuantiles incompatibles")
        m = v[:, 1]
        u = float(m.std())
        cen = float(np.median(m) if k == "t" else m.mean())
        lo, hi = (float(max(FLOOR[k], a + u)) for a in np.diff(v, axis=1).mean(0))
        r[k] = [cen, lo, hi, u]
    return r


def quantile(a, level=0.90):
    v = sorted(a)
    k = ceil((len(v) + 1) * level)
    if k > len(v):
        raise ValueError("Faltan manos independientes")
    return float(v[k - 1])


def calibration(samples):
    # Una puntuación por mano y magnitud: la peor entre los videos legibles de esa mano.
    result = {}
    for k in AXES:
        by_hand = defaultdict(list)
        for i, target, p in samples:
            if target[k] is None:
                continue
            y = target[k]
            m, lw, uw, _ = p[k]
            err = y - m
            by_hand[i].append((abs(err), max(-err / lw, err / uw), err / uw))
        a = np.stack([np.max(v, 0) for v in by_hand.values()])
        result[k] = dict(
            hands=len(a),
            fixed=quantile(a[:, 0]),
            double=quantile(a[:, 1]),
            upper=quantile(a[:, 2]),
            count=sum(map(len, by_hand.values())),
        )
    return result


def intervals(p, adj):
    bounds = {}
    for k in AXES:
        m, lw, uw, std = p[k]
        a = adj[k]
        # Los límites de las dos magnitudes ópticas respetan el mínimo físico simulado.
        bounds[k] = dict(
            center=m,
            lo=max(0.0, m - a["double"] * lw),
            hi=max(0.0, m + a["double"] * uw),
            upper=max(0.0, m + a["upper"] * uw),
            sd=std,
        )
    return bounds


def supervised(name):
    from lotes70 import table, truth

    with np.load(truth(name), allow_pickle=False) as f:
        for (r, b, p), key, d, g in zip(table(name), f["keys"], f["d"], f["g"], strict=True):
            assert key == r["key"]
            target = dict(g=float(g), d=float(d), t=None)
            if r["T"] is not None and p["reference"]:
                target["t"] = r["T"] + r["start"] - p["reference"]["start"]
            yield r, b, p, target


def fit(name):
    assert name in ("calibra", "69-ajuste", "verifica")
    return calibration(
        [
            (r["seed"], target, components(p["signal"]))
            for r, b, p, target in supervised(name)
            if p["signal"]
        ]
    )


def audit(records, k, adj):
    a = adj[k]
    points = []
    for r, p, t in records:
        if not p or t[k] is None:
            continue
        m, lw, uw, _ = p[k]
        y = t[k]
        err = y - m

        # Pérdida de intervalos del 90 %. Penalizar tanto las bandas anchas como las omisiones.
        def test(lo, hi):
            return [float(lo <= y <= hi), hi - lo, hi - lo + 20 * max(lo - y, y - hi, 0.0)]

        baseline = test(max(0.0, m - a["fixed"]), max(0.0, m + a["fixed"]))
        trial = test(max(0.0, m - a["double"] * lw), max(0.0, m + a["double"] * uw))
        points.append(
            [
                r["seed"],
                abs(err),
                -err,
                abs(y),
                float(-lw <= err <= uw),
                float(err <= uw * a["upper"]),
                *baseline,
                *trial,
            ]
        )
    if not points:
        return {}
    x = np.asarray(points)
    hands = np.unique(x[:, 0])

    # ¿Toda la familia queda dentro de la banda? Evitar tratar los hermanos como independientes.
    def joint(col):
        return float(np.mean([x[x[:, 0] == i, col].min() for i in hands]))

    keys = (
        "mae",
        "bias",
        "zero",
        "raw",
        "upper",
        "fixed",
        "fixedWidth",
        "fixedScore",
        "coverage",
        "width",
        "score",
    )
    return dict(
        n=len(x),
        hands=len(hands),
        joint=joint(9),
        jointUpper=joint(5),
        jointFixed=joint(6),
        **dict(zip(keys, map(float, x[:, 1:].mean(0)), strict=True)),
    )
