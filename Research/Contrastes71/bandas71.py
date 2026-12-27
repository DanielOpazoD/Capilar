"""Intervalos por mano, sin recortar a cero el exceso de color tras una recuperación."""

from collections import defaultdict

import numpy as np
from bandas70 import components, quantile

AXES = ("d", "g", "m", "t")


def summarize(q):
    c = components(q)
    a = np.asarray(q["m"])
    if a.shape != (3, 3) or not np.isfinite(a).all() or (np.diff(a, axis=1) < 0).any():
        raise ValueError("Cuantiles del mínimo no ordenados")
    sd = float(a[:, 1].std())
    lo, hi = np.diff(a, axis=1).mean(0) + sd
    c["m"] = [float(a[:, 1].mean()), max(0.003, float(lo)), max(0.003, float(hi)), sd]
    return c


def calibrate(samples):
    result = {}
    for k in AXES:
        grouped = defaultdict(list)
        for seed, target, parts in samples:
            if target[k] is None:
                continue
            mu, lo, hi, _ = parts[k]
            e = target[k] - mu
            grouped[seed].append((abs(e), max(-e / lo, e / hi), e / hi))
        u = np.stack([np.max(v, axis=0) for v in grouped.values()])
        result[k] = dict(
            hands=len(grouped),
            movies=sum(map(len, grouped.values())),
            fixed=quantile(u[:, 0]),
            radius=quantile(u[:, 1]),
            upper=quantile(u[:, 2]),
        )
    return result


def intervals(parts, adj):
    return {
        k: dict(
            center=m,
            lo=m - lo * adj[k]["radius"],
            hi=m + hi * adj[k]["radius"],
            upper=m + hi * adj[k]["upper"],
            sd=sd,
        )
        for k, (m, lo, hi, sd) in parts.items()
    }


def audit(data):
    out = {}
    for k in AXES:
        rows = [v for v in data if v["target"] and v["target"][k] is not None]
        if not rows:
            continue
        hands = defaultdict(list)
        y = []
        for v in rows:
            b = v["bands"][k]
            real = v["target"][k]
            score = b["lo"] <= real <= b["hi"]
            hands[v["r"]["seed"]].append(score)
            y.append(
                (b["center"] - real, score, b["hi"] - b["lo"], b["upper"] >= real, real, b["center"])
            )
        err, covers, width, capped, truth, pred = np.asarray(y).T
        slope = float(np.cov(truth, pred, ddof=0)[0, 1] / truth.var()) if truth.var() > 1e-9 else None
        out[k] = dict(
            count=len(rows),
            hands=len(hands),
            coverage=float(covers.mean()),
            joint=float(np.mean([all(values) for values in hands.values()])),
            width=float(width.mean()),
            upperCoverage=float(capped.mean()),
            mae=float(np.abs(err).mean()),
            bias=float(err.mean()),
            slope=slope,
        )
    return out
