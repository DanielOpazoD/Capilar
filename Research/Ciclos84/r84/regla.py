"""Revisar la fecha previa con una mezcla limitada por el desacuerdo de las redes."""

import numpy as np


def clocks(outputs):
    p, t, _ = outputs
    mean = (p * t).sum(2)
    idx = np.maximum(0, (p.cumsum(2) < 0.5).sum(2)).clip(max=37)
    med = np.take_along_axis(t, idx[:, :, None], axis=2)[:, :, 0]
    m = np.median(mean, axis=1)
    other = np.median(med, axis=1)
    byfamily = mean.reshape(-1, 4, 3).mean(2)
    no_time = (byfamily[:, 1] + byfamily[:, 3]) * 0.5
    absolute = (byfamily[:, 0] + byfamily[:, 2]) * 0.5
    center = np.column_stack([m, other, no_time, absolute, 0.5 * (m + other)])
    sd = mean.std(1)
    width = np.sqrt((p * (t - mean[:, :, None]) ** 2).sum(2)).mean(1)
    return center, sd, width


def prior(a, before):
    baseline = np.array([(b or {}).get("t90", -1) for b in before])
    shift = (
        np.array([(b or {}).get("onset", x) for b, x in zip(before, a.start)]) - a.start
    )
    return baseline, shift


def adjust(b, offset, e, route, strength):
    centers, sd, width = e
    change = centers[:, route] - offset - b
    agreement = np.exp(-((sd / 0.36) ** 2 + (width / 0.95) ** 2) * 0.5)
    eligible = (
        (b > 0)
        & (abs(offset) < 0.11)
        & (abs(change) < 1.0)
        & (width < 1.1)
        & (sd < 0.5)
    )
    return np.where(
        eligible, b + np.clip(change * agreement * strength, -0.20, 0.20), b
    )


def learn(a, before, outputs, t, shifts, split):
    b, offset = prior(a, before)
    signals = clocks(outputs)
    valid = (split == 2) & (b > 0) & (t > 0)
    slow = valid & (t >= 6)

    def stats(p):
        data = {}
        for name, idx in [("global", valid), ("slow", slow)]:
            err = abs(p[idx] - t[idx])
            data[name] = dict(
                n=len(err),
                hits=int((err < 0.5).sum()),
                mae=float(err.mean()),
                bias=float((p[idx] - t[idx]).mean()),
            )
        return data

    base = stats(b)
    candidates = []
    for route in range(5):
        for strength in (0.2, 0.35, 0.5):
            r = dict(route=route, strength=strength)
            v = adjust(b, offset, signals, **r)
            result = stats(v)
            delta = [base[k]["mae"] - result[k]["mae"] for k in base]
            hits = [result[k]["hits"] - base[k]["hits"] for k in base]
            quality = float(sum(delta) + 0.008 * sum(hits) - 0.006 * strength)
            candidates.append((min(hits) >= 0 and min(delta) >= 0, quality, r, result))
    ok, quality, p, after = max(candidates, key=lambda z: z[:2])
    return p, dict(
        before=base,
        after=after,
        noninferior=bool(ok),
        alternatives=len(candidates),
        score=quality,
    )


def apply(a, before, outputs, p):
    b, offset = prior(a, before)
    est = adjust(b, offset, clocks(outputs), p["route"], p["strength"])
    results = []
    reasons = []
    for e, y, start in zip(before, est, a.start):
        if e is None or e["t90"] == y:
            results.append(e)
            reasons.append("sin admisión" if e is None else "conservada")
        else:
            results.append(dict(e, t90=float(y), at=float(max(e["at"], start + 9.9))))
            reasons.append("reloj ordinal")
    return results, reasons
