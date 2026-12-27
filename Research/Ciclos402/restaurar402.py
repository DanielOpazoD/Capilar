"""Transferencia CRF 28 → 18. Estimar el cambio esperable por zona sin conocer el códec."""

import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Pesos402.json"


def predictors(x):
    if x.ndim != 3 or x.shape[1:] != (38, 96) or not np.isfinite(x).all():
        raise ValueError("Perfil no válido")
    a = x[:, :, 80:93].astype(float)
    b = np.pad(a, ((0, 0), (2, 2), (0, 0)), mode="edge")
    mean = (b[:, :-4] + b[:, 1:-3] + a + b[:, 3:-1] + b[:, 4:]) / 5
    med = np.median(a, 2, keepdims=True)
    dev = a - med
    jitter = a - mean
    signals = [a, dev, jitter, b[:, 4:] - b[:, :-4], abs(jitter), abs(dev)]
    for k in (72, 74, 75, 76, 77, 95):
        v = x[:, :, k : k + 1].astype(float)
        signals.extend([v + 0 * a, v * jitter, v * dev])
    return np.stack(signals, axis=-1)


@lru_cache
def weights():
    return json.loads(FILE.read_text())


def restore(x, params=None):
    q = params if params is not None else weights()
    a = x[:, :, 80:93]
    pred = predictors(x)
    correction = np.clip(
        ((pred - q["center"]) / q["scale"]).clip(-5, 5) @ q["beta"] + q["bias"],
        -0.12,
        0.12,
    )
    correction[~np.any(x, axis=(1, 2))] = 0
    return np.concatenate(
        [
            a + correction,
            correction.mean(2, keepdims=True),
            abs(correction).mean(2, keepdims=True),
            correction.std(2, keepdims=True),
        ],
        2,
    ).astype("f")


def fit(x, y):
    a = predictors(x).reshape(-1, 24)
    t = y.reshape(-1).astype(float)
    m = a.mean(0)
    s = a.std(0).clip(0.001)
    z = ((a - m) / s).clip(-5, 5)
    beta = np.linalg.solve(
        z.T @ z + len(t) * 0.03 * np.eye(z.shape[1]), z.T @ (t - t.mean())
    )
    return {
        "center": m.tolist(),
        "scale": s.tolist(),
        "beta": beta.tolist(),
        "bias": float(t.mean()),
    }


def aligned(rows):
    groups = defaultdict(dict)
    for i, r in enumerate(rows):
        if r["m"]["valid"]:
            groups[
                r["seed"], r["feed"], r["case"], r["family"], r["motion"], r["light"]
            ][r["crf"]] = i
    for g in groups.values():
        if 18 in g and 28 in g:
            hi, lo = g[18], g[28]
            if abs(rows[hi]["m"]["start"] - rows[lo]["m"]["start"]) < 0.05:
                yield hi, lo


def report(x, hi, lo, params):
    def err(k):
        return float(np.mean(abs(k - x[hi, :, 80:93])) * 25)

    return {
        "pairs": len(lo),
        "input": err(x[lo, :, 80:93]),
        "restored": err(restore(x[lo], params)[:, :, :13]),
        "drift18": err(restore(x[hi], params)[:, :, :13]),
    }


def main():
    import banco390
    from datos396 import U

    rr = banco390.read()
    xx = np.load(U / "features.npy", mmap_mode="r")[7784:]
    hh, ll = np.array(list(aligned(rr))).T
    train = np.array([int(rr[j]["seed"]) % 4 != 0 for j in hh])
    hi, lo = hh[train], ll[train]
    assert len(hi) > 150 and len(hh) - len(hi) > 30
    target = xx[hi, :, 80:93] - xx[lo, :, 80:93]
    params = fit(
        np.concatenate((xx[lo], xx[hi])),
        np.concatenate((target, np.zeros_like(target))),
    )
    FILE.write_text(json.dumps(params, indent=2) + "\n")
    output = {
        k: report(xx, hh[m], ll[m], params)
        for k, m in [("training", train), ("heldout", ~train)]
    }
    print(output)
    (HERE / "Compresion402.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
