"""Criterios de desarrollo. La auditoría externa vuelve a puntuar cada MP4."""

import numpy as np


def prob(z):
    return np.exp(z - np.logaddexp.reduce(z, axis=-1, keepdims=True))


def clocks(h):
    p = prob(h)
    t = np.arange(38) * 0.25 + 0.5
    mean = p @ t
    width = np.sqrt((p * (mean[:, :, None] - t) ** 2).sum(-1))
    peak = np.argmax(p, 2)
    local = p * (np.abs(np.arange(38) - peak[:, :, None]) <= 2)
    mode = (local @ t) / local.sum(2)
    return np.median(mean, 1), np.median(mode, 1), mean.std(1), width.mean(1)


def initial(before, a):
    return (
        np.array([(b or {}).get("t90", -1.0) for b in before]),
        np.array([(b or {}).get("onset", 0.0) for b in before]) - a.start,
    )


def metrics(t, dates):
    out = {}
    for g, mask in [("all", t > 0), ("slow", t >= 6)]:
        e = np.abs(dates - t)[mask & (dates > 0)]
        out[g] = dict(
            valid=len(e),
            hit=int((e < 0.5).sum()),
            mae=float(e.mean()) if len(e) else 10.0,
            precision=float((e < 0.5).mean()) if len(e) else 0.0,
        )
    out["fp"] = int(((t < 0) & (dates > 0)).sum())
    return out


def selection(old, t, candidates):
    base = metrics(t, old)
    best = (-float("inf"), None, None)
    count = passed = 0
    for p, dates in candidates:
        count += 1
        m = metrics(t, dates)
        if ((dates > 0) & (t < 0) & (old < 0)).any():
            continue
        if any(
            m[g][j] < base[g][j]
            for g in ("all", "slow")
            for j in ("valid", "hit", "precision")
        ):
            continue
        if any(m[g]["mae"] > base[g]["mae"] + 1.0e-10 for g in ("all", "slow")):
            continue
        passed += 1
        score = 4 * (base["fp"] - m["fp"]) + sum(
            m[g]["hit"] - base[g]["hit"] + 20 * (base[g]["mae"] - m[g]["mae"])
            for g in ("all", "slow")
        )
        if score > best[0]:
            best = (score, p, m)
    if best[1] is None:
        raise ValueError("Sin política segura en calibración")
    return best[1], dict(
        before=base, after=best[2], utility=best[0], feasible=passed, alternatives=count
    )


def update(a, before, dates, reason):
    events = []
    why = []
    for b, t, start in zip(before, dates, a.start):
        if t <= 0:
            e = None
            note = "veto óptico" if b else "sin evidencia suficiente"
        elif b and abs(b["t90"] - t) < 1e-7:
            e = b
            note = "conservada"
        else:
            onset = float(b["onset"] if b else start)
            assert 0 < t <= 9.9 + start - onset + 1e-6
            e = dict(t90=float(t), onset=onset, at=float(start + 9.9))
            note = reason
        events.append(e)
        why.append(note)
    return events, why
