"""Métricas por mano. Reproducibles a partir de las lecturas del 221 sin leer perfiles."""

import numpy as np
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text())


def compare(r, k):
    e = r[k]
    valid = (
        e is not None and r["T"] is not None and e["at"] + 1e-7 >= r["start"] + r["T"]
    )
    fp = e is not None and not valid
    if e is not None:
        assert 0 < e["t90"] <= 10 and e["at"] >= e["onset"] >= 0
    return abs(e["t90"] - r["T"]) if valid else np.nan, fp


def summary(rows, key):
    errors, fp = zip(*(compare(r, key) for r in rows)) if rows else ([], [])
    e = np.array(errors)
    v = np.isfinite(e)
    pos = sum(r["T"] is not None for r in rows)
    false = [r["key"] for r, b in zip(rows, fp) if b]
    return dict(
        total=len(rows),
        positive=pos,
        controls=len(rows) - pos,
        valid=int(v.sum()),
        precision=float((e[v] < 0.5).mean()) if v.any() else None,
        hit=int((e < 0.5).sum()),
        coverage=float(v.sum() / pos) if pos else None,
        mae=float(e[v].mean()) if v.any() else None,
        large=int((e >= 1).sum()),
        early=sum(
            int(e[i] >= 0.5 and r[key]["t90"] < r["T"]) for i, r in enumerate(rows)
        ),
        fp=len(false),
        false=false,
    )


def resample(rows, k):
    rng = np.random.default_rng(202203)
    draws = np.zeros((30000, 2, 5))
    for label in ["173", "deriva", "estres"]:
        by = {}
        for r in rows:
            if r["bank"] != label:
                continue
            z = by.setdefault(r["seed"], np.zeros((2, 5)))
            for i, v in enumerate([k, "220"]):
                err, fp = compare(r, v)
                z[i] += [
                    r["T"] is not None,
                    np.isfinite(err),
                    err < 0.5,
                    err if np.isfinite(err) else 0,
                    err >= 1,
                ]
        h = np.stack(list(by.values()))
        w = rng.dirichlet(np.ones(len(h)), len(draws)) * len(h)
        draws += (w @ h.reshape(len(h), -1)).reshape(draws.shape)
    n, v, h, err, l = np.moveaxis(draws, -1, 0)
    diffs = {}
    for key, m in dict(
        coverage=v / n, hit=h / n, precision=h / v, mae=err / v, large=l / n
    ).items():
        d = m[:, 1] - m[:, 0]
        diffs[key] = dict(
            mean=float(d.mean()),
            interval=np.quantile(d, [0.025, 0.975]).tolist(),
            better=float((d < 0 if key in ("mae", "large") else d > 0).mean()),
        )
    diffs["joint"] = float(
        np.mean(
            (v[:, 1] > v[:, 0])
            & ((h / v)[:, 1] > (h / v)[:, 0])
            & ((err / v)[:, 1] <= (err / v)[:, 0])
            & (l[:, 1] <= l[:, 0])
        )
    )
    return diffs


KEYS = ["202", "208", "214", "220"]


def report(rows, key):
    z = summary(rows, key)
    z["hands"] = len({r["seed"] for r in rows})
    z["measuredHands"] = len(
        {r["seed"] for r in rows if np.isfinite(compare(r, key)[0])}
    )
    return z


def scores(rows, idx):
    obs = [r for r in rows if "forecast" in r]
    y = np.array([r["T"] if r["T"] is not None else np.inf for r in obs])
    probs = np.array([r["forecast"] for r in obs])
    q = probs.mean(1) if idx == 4 else probs[:, idx % 4]
    assert (q[:, 39] <= q[:, 40] + 2e-6).all() and (
        q[:, 40] <= 1 - q[:, 38] + 2e-6
    ).all()

    assert np.isfinite(q).all() and np.allclose(q[:, :39].sum(1), 1, atol=1e-5)
    event = np.isfinite(y)
    crossing = 1 - q[:, 38]
    w = q[:, :38].clip(1e-10)
    w /= w.sum(1, keepdims=True)
    axis = 0.5 + 0.25 * np.arange(38)
    c = w.cumsum(1)
    j = (c < 0.5).sum(1)
    i = np.arange(len(j))
    med = axis[j] + 0.25 * (0.5 - c[i, j]) / w[i, j]
    residual = med - y
    hit = abs(w @ (axis - 0.125) - y) < 0.5

    def part(lo, hi):
        mask = (y >= lo) & (y < hi)
        return dict(
            n=int(mask.sum()),
            bias=float(residual[mask].mean()) if mask.any() else None,
            mae=float(abs(residual[mask]).mean()) if mask.any() else None,
        )

    return dict(
        n=len(y),
        positive=int(event.sum()),
        brier=float(np.mean((crossing - event) ** 2)),
        ece=ece(crossing, event),
        brierConfidence=float(np.mean((q[:, 39] - hit) ** 2)),
        brierCrossForHit=float(np.mean((crossing - hit) ** 2)),
        conditionalMAE=float(abs(residual[event]).mean()),
        hits=int((abs(residual) < 0.5).sum()),
        control90=int((~event & (crossing > 0.90)).sum()),
        active90=int((event & (crossing > 0.90)).sum()),
        bands=[part(v, v + 0.25) for v in np.arange(6, 8, 0.25)],
        wide=[part(v, v + 1) for v in range(4, 9)],
    )


def ece(p, y):
    binid = np.minimum(9, np.floor(10 * np.clip(p, 0, 1)).astype(int))
    return float(sum(abs((p - y)[binid == j].sum()) for j in range(10)) / len(p))


def auc(p, y):
    a = p[y][:, None] - p[~y]
    return float(((a > 0) + 0.5 * (a == 0)).mean())


def matched(rows, ref, new="220"):
    common = [r for r in rows if r[ref] and r[new]]
    return dict(
        prior=report(common, ref),
        now=report(common, new),
        gained=report([r for r in rows if not r[ref] and r[new]], new),
        lost=report([r for r in rows if r[ref] and not r[new]], ref),
    )


def strata(rows):
    slow = [r for r in rows if r["bank"] == "estres"]
    groups = dict(
        total=rows,
        principal=[r for r in rows if r["bank"] == "173"],
        deriva=[r for r in rows if r["bank"] == "deriva"],
        estres=slow,
        base=[r for r in slow if r["contrast"] == 1],
        alto=[r for r in slow if r["contrast"] > 1],
    )
    for j, (a, b) in enumerate([(0, 3), (3, 6), (6, 8), (8, 11)]):
        groups["t" + str(j)] = [
            r for r in rows if r["T"] is not None and a <= r["T"] < b
        ]
    return groups
