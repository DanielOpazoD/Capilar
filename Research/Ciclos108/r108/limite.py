"""Dos explicaciones de los mismos RGB. Condicional al modelo de ganancia."""

from pathlib import Path
import numpy as np
import json

HERE = Path(__file__).resolve().parent
GAMMA = 2.2


def linear(x):
    return (x / 255.0) ** GAMMA


def encode(x):
    return 255.0 * np.maximum(0, x) ** (1 / GAMMA)


def measures(x, y):
    a, b = linear(x), linear(y)
    assert np.all(b > 0) and np.all(a > 0)
    local = a / b
    common = (a * b).sum(-2, keepdims=True) / (b * b).sum(-2, keepdims=True)
    gray = (a * b).sum(-1, keepdims=True) / (b * b).sum(-1, keepdims=True)
    shared = encode(b * common)
    residual = abs(x - encode(b * local)).max()
    assert residual < 1e-8
    quantized = np.rint(x) != np.rint(y)
    return dict(
        fixedMAE=float(abs(x - y).mean()),
        maxDifference=float(abs(x - y).max()),
        unchanged8bit=float(1 - quantized.mean()),
        achromaticMAE=float(abs(x - encode(b * gray)).mean()),
        commonMAE=float(abs(x - shared).mean()),
        localMaxGainChangePct=float(abs(local - 1).max() * 100),
        localError=float(residual),
    )


def at(d, q, value):
    ix = np.flatnonzero((d[1:] <= value) & (d[:-1] > value))
    if not len(ix):
        return None
    j = ix[0]
    p = (value - d[j]) / (d[j + 1] - d[j])
    return encode(linear(q[j]) * (1 - p) + linear(q[j + 1]) * p)


def summary(rows):
    return dict(
        n=len(rows),
        **{
            k: dict(
                zip(
                    ["p10", "median", "p90", "max"],
                    map(float, np.percentile([r[k] for r in rows], [10, 50, 90, 100])),
                )
            )
            for k in rows[0]
        },
    )


def oracle(signals):
    # Ensayo de sensibilidad, no modelo de ruido de un teléfono concreto.
    rng = np.random.default_rng(108727)
    a, b = np.moveaxis(np.array(signals), 1, 0)
    aim = np.stack([a, b], 1)[:, :, None]
    estimates = []
    for noise in [0.0, 0.25, 1.0, 2.0]:
        err = rng.normal(size=(len(a), 2, 128, 13, 3)) * noise
        for shared in (False, True):
            drift = rng.normal(size=(len(a), 2, 128, 1, 3)) * noise if shared else 0.0
            observed = np.rint(np.clip(aim + err + drift, 0, 255))
            delta = np.square(observed - aim[:, ::-1]).mean((-1, -2)) - np.square(
                observed - aim
            ).mean((-1, -2))
            result = (delta > 1e-10) + 0.5 * (np.abs(delta) <= 1e-10)
            estimates.append(
                dict(sigma=noise, extraCommon=shared, accuracy=float(result.mean()))
            )
    return estimates


def run():
    home = HERE.parents[2] / "build/ciclos102"
    rows = json.loads((home / "107/registros.json").read_text())
    with np.load(home / "luz/107.npz") as f:
        x = f["rgbCanonical"].astype(float)
        d = f["canonical"].astype(float)
        ids = dict(zip(f["keys"], range(len(x))))
    index = {(r["seed"], r["slot"]): ids[r["key"]] for r in rows}
    one = []
    signals = []
    pairs = []
    demo = None
    for (seed, slot), i in index.items():
        if slot not in (0, 2):
            continue
        j = index[seed, slot + 1]
        assert d[i].min() <= 0.1 and d[j].min() > 0.1
        q = measures(x[i], x[j])
        pairs.append(q)
        p0 = at(d[i], x[i], 0.11)
        p1 = at(d[i], x[i], 0.10)
        if p0 is not None and p1 is not None:
            signals.append((p0, p1))
            one.append(measures(p1, p0))
        if demo is None and slot == 2:
            demo = dict(
                seed=seed,
                slot=slot,
                trueRecovery=(1 - d[i]).tolist(),
                stopped=(1 - d[j]).tolist(),
                rgb=x[i].tolist(),
                control=x[j].tolist(),
                gain=(linear(x[i]) / linear(x[j])).tolist(),
            )
    assert len(pairs) == 192
    report = dict(
        gamma=GAMMA,
        near=summary(one),
        identical8bit=sum(r["unchanged8bit"] == 1 for r in one),
        noise=oracle(signals),
        sequences=summary(pairs),
        missingNear=len(pairs) - len(one),
        example=demo,
    )
    (HERE / "Limite.json").write_text(
        json.dumps(report, indent=1, allow_nan=False) + "\n"
    )
    print({k: v for k, v in report.items() if k != "example"})


if __name__ == "__main__":
    run()
