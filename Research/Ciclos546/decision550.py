"""Regla de rescate. No usa los campos de referencia ni la duración posterior verdadera."""

import json
import numpy as np
from contacto546 import HERE, Z, WORK, GROUPS
from canales547 import STEPS


def evidence(x, p, prev, meta):
    # 4 ramas, 4 semillas, 31 observaciones cada 1/15 s y 6 salidas.
    n = len(prev)
    assert p.shape == (n, 4, 4, 31, 6) and x.shape == (n, 31, 451)
    h = (x[:, :, -1] > 0).sum(1) - 1
    j = np.maximum(h[:, None] + np.arange(-2, 1), 0)
    v = p.transpose(0, 3, 1, 2, 4)[np.arange(n)[:, None], j]
    end = (STEPS[h.clip(0)] + 7) / 30
    old, stable, s, t, event, hit, level, agree, flow, identity, bg, drop = prev.T
    # Las ramas espacial con y sin derivadas son las que participan en el rescate.
    v2 = v[:, :, 2:, :, :].reshape(n, 3, 8, 6)
    q = v2.mean(2)
    event2, hit2, time2, level2, same2, _ = q.min(1).T
    clock = np.median(v2[:, -1, :, 2], axis=1)
    spread = v2[:, -1, :, 2].std(1)
    diff = abs(q[:, 0, 2] - q[:, -1, 2])
    # Medir la masa fiable dentro de la huella, conservando posiciones de borde.
    field = x[:, :, :441].reshape(n, 31, 49, 9)
    w = field[:, 3, :, 8].sum(1)
    mask = (x[:, :, -1] > 0) & (np.arange(31)[None] >= 3)
    fixed = np.min(np.where(mask[:, :, None, None], field[:, :, :, 3:6], 2), axis=1)
    usable = fixed[:, :, :2].min(2).sum(1) / np.maximum(w, 0.1)
    contact = field[:, 3, :, 6].sum(1) / np.maximum(w, 0.1)
    ok = np.array(
        [
            r["onset"] >= 0.55
            and r["quality"] >= 4
            and not r["veto"]
            and r["confidence"] >= 0.90
            and r["second"] <= 0.05
            for r in meta
        ]
    )
    ok &= (h >= 12) & (end >= 1.2) & (contact > 0.60) & (w > 5) & (usable > 0.50)
    ok &= (
        (identity >= 0.86)
        & (same2 >= 0.80)
        & (flow > 0.40)
        & (agree >= 0.60)
        & (drop > 0.035)
        & (bg > 0.90)
    )
    ok &= (
        (event > 0.88)
        & (event2 > 0.86)
        & (clock >= 0.38)
        & (clock < end - 0.17)
        & (spread < 0.26)
        & (diff < 0.20)
        & (abs(clock - t) < 0.36)
    )
    # Rescate solo con confirmación persistente. Las probabilidades son puntuaciones de red.
    confidence = hit2 - 0.5 * v2[:, :, :, 1].std(2).mean(1)
    score = 0.45 * s + 0.45 * confidence + 0.10 * hit
    ok &= (level > 0.88) & (level2 > 0.88) & (hit2 > 0.50)
    # La misma política rige en todas las exposiciones. El reloj existente queda intacto.
    estimate = 0.5 * (t + clock)
    ok &= (estimate >= 0.36) & (estimate <= end - 0.10)
    return dict(
        old=old,
        eligible=ok,
        score=score,
        estimate=estimate,
        hit=v[:, -1, :, :, :].mean(2)[:, :, 1],
        clock=v[:, -1, :, :, :].mean(2)[:, :, 2],
        ok=mask.sum(1) >= 10,
        usable=usable,
        contact=contact,
        confidence=confidence,
        identity=identity,
        spread=spread,
        oldStable=stable.astype(bool),
        oldScore=s,
    )


def decide(row, cut):
    return np.where(
        np.isfinite(row["old"]),
        row["old"],
        np.where(row["eligible"] & (row["score"] > cut), row["estimate"], np.nan),
    )


def inputs(group, meta):
    with np.load(Z / (group + ".npz")) as f:
        x = f["x"]
    return evidence(
        x, np.load(Z / (group + "550.npy")), np.load(Z / (group + "544.npy")), meta
    )


def calibrate():
    from relojes545 import Signals

    parts = []
    for file, idx in [
        (WORK / "cal.npz", slice(96 * 9, None)),
        (WORK / "test.npz", slice(None)),
        (WORK / "replica/test.npz", slice(None)),
    ]:
        d = Signals(file)
        parts.append(
            (d.m[idx], d.anatomy[idx, 4] & d.anatomy[idx, 0], d.y[idx], d.hit[idx])
        )
    m = sum((a[0] for a in parts), [])
    assert [r["seed"] for r in m[::9]] == GROUPS["ajuste"]
    ok, y, hit = [np.concatenate([a[j] for a in parts]) for j in range(1, 4)]
    ev = inputs("ajuste", m)
    bad = ~ok | ~hit | (abs(ev["estimate"] - y) >= 0.5)
    # Límite por el peor error de desarrollo más el margen de seguridad de 544.
    danger = ev["eligible"] & bad
    worst = max(0.0, float(ev["score"][danger].max(initial=0)))
    cut = max(0.65, worst + 0.015)
    b = decide(ev, cut)
    new = np.isfinite(b) & ~np.isfinite(ev["old"])
    assert not np.any(bad & new)
    card = dict(
        hands=len(m) // 9,
        clips=len(m),
        visible=int(hit.sum()),
        eligible=int(ev["eligible"].sum()),
        negativesPassing=int(danger.sum()),
        maxUnsafe=worst,
        margin=0.015,
        cut=cut,
        baseNumbers=int(np.isfinite(ev["old"]).sum()),
        added=int(new.sum()),
        handsAdded=int(new.reshape(-1, 9).any(1).sum()),
    )
    print(card)
    (HERE / "Ajuste550.json").write_text(json.dumps(card, indent=2) + "\n")


if __name__ == "__main__":
    calibrate()
