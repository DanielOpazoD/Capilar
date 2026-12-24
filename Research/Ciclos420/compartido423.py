"""Perfiles ópticos independientes del reloj. Contraste de recuperación y detención."""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Pesos423.npz"


def features(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 3 or x.shape[1:] != (38, 124) or not np.isfinite(x).all():
        raise ValueError("Se esperan perfiles finitos N × 38 × 124")
    features = []
    # Dos correcciones distintas. La segunda conserva escala y contraste físicos relativos.
    for start in (36, 80):
        z = x[:, :, start : start + 13]
        initial = z[:, :4].mean(1)
        anchor = np.maximum(np.median(initial, 1, keepdims=True), 0.08)
        scale = np.hypot(initial, 0.22 * anchor + 0.04)
        normalized = z / scale[:, None]
        centered = initial - initial.mean(1, keepdims=True)

        # Proyección de la huella. Se anula una traslación común de color.
        def footprint(a, centered=centered):
            return (a * centered).mean(1) / ((centered**2).mean(1) + 0.01)

        features += [anchor[:, 0], initial.std(1), (initial > 0.15).mean(1)]
        for frames in (4, 8, 12):
            q = normalized[:, -2 * frames :]
            a, b = np.split(q, 2, axis=1)
            trend = a.mean(1) - b.mean(1)
            residual = b.mean(1)
            before, after = np.split(z[:, -2 * frames :], 2, axis=1)
            raw = before.mean(1) - after.mean(1)
            noise = np.diff(q, axis=1).std(1)
            slope = trend / np.hypot(noise, 0.035)
            vote = np.tanh(slope)
            # Comparación longitudinal en cada ancla y diferencial entre coronas.
            features += [
                np.median(residual, 1),
                np.median(trend, 1),
                np.median(noise, 1),
                np.mean(vote, 1),
                vote.std(1),
                np.mean(vote[:, :5], 1) - np.mean(vote[:, 5:], 1),
                np.median(slope, 1),
                np.median(raw, 1),
                np.std(raw, 1),
                np.std(residual, 1),
                footprint(raw),
                footprint(after.mean(1)),
                ((raw - raw.mean(1, keepdims=True)) * centered).mean(1)
                / np.hypot(0.002, raw.std(1) * initial.std(1)),
                np.mean(np.tanh((0.1 - residual) / np.hypot(noise, 0.025)), 1),
                np.mean(np.tanh((0.1 - residual) / np.hypot(noise, 0.025)) * vote, 1),
            ]
            # Persistencia del movimiento frente a una sola oscilación.
            a1, a2, b1, b2 = [v.mean(1) for v in np.split(q, 4, axis=1)]
            features += [
                np.mean(np.tanh((u - v) / np.hypot(noise, 0.025)), 1)
                for u, v in ((a1, a2), (a2, b1), (b1, b2))
            ]
    chroma = x[:, :, 52] - x[:, :, 53] / 1.25
    for s in (chroma, x[:, :, 74], x[:, :, 75], x[:, :, 78], x[:, :, 96], x[:, :, 107]):
        features += [
            s[:, -5:].mean(1),
            s[:, -10:-5].mean(1) - s[:, -5:].mean(1),
            s[:, -10:].std(1),
        ]
    return np.stack(features, 1)


def basis(f, mean, scale):
    v = ((f - mean) / scale).clip(-4, 4)
    return np.column_stack((v, np.tanh(v), np.abs(v)))


def score(x):
    """Puntuación retrospectiva. La falta de seguimiento inhibe la salida."""
    f = features(x)
    with np.load(FILE, allow_pickle=False) as p:
        u = basis(f, p["mean"], p["scale"])
        logit = p["offset"] + p["slope"] * (u @ p["weights"])
        prob = 1 / (1 + np.exp(-logit.clip(-35, 35)))
    return np.where(np.any(np.asarray(x)[:, :, 36:49] != 0, axis=(1, 2)), prob, 0.0)


def read(k):
    path = HERE.parent / f"Ciclos{k - 4}" / f"Evaluacion{k}.csv"
    with path.open() as f:
        return list(csv.DictReader(f))


def mates(rows):
    def key(r):
        return tuple(r[k] for k in ("seed", "family", "light", "motion", "crf"))

    controls = {key(r): i for i, r in enumerate(rows) if r["case"] == "detenida"}
    i = np.array([k for k, r in enumerate(rows) if r["case"] == "llega"], int)
    j = np.array([controls[key(rows[k])] for k in i], int)
    assert len(i) == len(controls) == len(set(j))
    return i, j


def train():
    import banco400
    import banco406
    import banco412
    from datos414 import Y
    from perdida417 import logistic
    from scipy.special import expit

    x = np.load(Y / "screen.npy", allow_pickle=False)
    rows = []
    split = []
    rng = np.random.default_rng(423)
    for k, bank in [(400, banco400), (406, banco406), (412, banco412)]:
        rr = read(k)
        order = bank.read()
        assert len(rr) == len(order) == 960
        assert all(
            r["sha"] == s["sha"]
            and r["key"] == s["key"]
            and bool(r["T"]) == bool(s["T"])
            for r, s in zip(rr, order, strict=True)
        )
        rows += rr
        hands = rng.permutation(sorted({r["seed"] for r in rr}))
        # Por banco, 32 manos para pesos, 8 de selección y 8 de calibración.
        split.extend(np.flatnonzero(hands == r["seed"])[0] // 8 for r in rr)
    split = np.array(split)
    assert x.shape == (len(rows), 38, 124)
    y = np.array([r["case"] == "llega" for r in rows], float)
    valid = np.array([r["valid"] in ("True", "1", "1.0") for r in rows])
    i, j = mates(rows)
    assert np.array_equal(split[i], split[j])
    same = np.array(
        [rows[a]["sha"] == rows[b]["sha"] for a, b in zip(i, j, strict=True)]
    )
    same |= np.all(x[i] == x[j], axis=(1, 2))
    keep = valid[i] & valid[j] & ~same
    valid[i] = valid[j] = keep
    train = (split < 4) & valid
    verify = (split == 4) & valid
    calib = (split == 5) & valid
    seq = [
        {r["seed"] for r, k in zip(rows, m, strict=True) if k}
        for m in (train, verify, calib)
    ]
    assert [len(m) for m in seq] == [96, 24, 24] and len(set.union(*seq)) == 144
    f = features(x)
    mean = f[train].mean(0)
    scale = f[train].std(0).clip(1e-4)
    u = basis(f, mean, scale)
    pair = train[i]
    gap = u[i[pair]] - u[j[pair]]
    # Objetivo mixto. La validación de familias se hace antes de la calibración.
    best = None
    for ridge in (32.0, 128.0, 512.0):
        for repeats in (1, 3):
            w = logistic(u[train], y[train], ridge, extra=np.tile(gap, (repeats, 1)))
            logit = u @ w[1:] + w[0]
            pred = expit(logit)
            stop = verify & (y == 0)
            # Controlar el error cuadrático en la cola de alta confianza.
            brier = np.mean((pred[verify] - y[verify]) ** 2)
            cost = brier + 0.12 * np.mean(pred[stop] ** 4)
            print(ridge, repeats, round(brier, 4), round(cost, 4))
            if best is None or cost < best[0]:
                best = (cost, ridge, repeats, w[1:])
    cost, ridge, repeats, w = best
    offset, slope = logistic((u[calib] @ w)[:, None], y[calib], 1.0, monotone=True)
    print("Seleccionado", ridge, repeats, slope, offset)
    np.savez(
        FILE,
        weights=w,
        mean=mean,
        scale=scale,
        offset=offset,
        slope=slope,
        ridge=ridge,
        repeats=repeats,
        excludedPairs=sum(same),
        pairs=sum(pair),
        train=sum(train),
        verify=sum(verify),
        calibrate=sum(calib),
        hands=np.array(sorted(set.union(*seq)), int),
    )


if __name__ == "__main__":
    train()
