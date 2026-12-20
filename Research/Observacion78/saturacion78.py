"""Intervención fotométrica en los perfiles de 77. Solo CPU. Sin entrenamiento."""

import json
from pathlib import Path
import torch
import numpy as np
from inferir77 import load, predict
from rasgos77 import describe, aligned, records, HOME

HERE = Path(__file__).resolve().parent


def attenuate(x, gain, restore=False):
    if gain < 1:
        raise ValueError("Solo aumento de exposición")
    x = x.astype("f")
    v = x.copy()

    # x 0,9 son incrementos respecto del MISMO basal rojo 12, con y sin corrección local.
    def limit(y):
        return np.minimum(255.0, gain * y) / (gain if restore else 1.0)

    old = x[..., 12]
    red = old + x[..., 0]
    if not (red.min() > -0.25 and red.max() < 255.25):
        raise ValueError("Rojo incompatible")
    # Evitar que la cuantización float16 cree cambios a ganancia unitaria.
    if gain == 1:
        return v, float((red >= 255).mean())
    v[..., 12] = limit(old)
    for k in (0, 9):
        v[..., k] = limit(old + x[..., k]) - v[..., 12]
    log0 = np.log((red + 14) / (old + 14))
    log1 = np.log((limit(red) + 14) / (limit(old) + 14))
    v[..., 18:20] += 240 * (log0 - log1)[..., None]
    assert np.isfinite(v).all()
    return v, float((gain * red >= 255).mean())


def summary(values, base, y, clipped):
    score, t = values[:, 0], values[:, 1]
    hit = y > 0
    assert len(score) == len(y) and np.all(np.isfinite(values))
    delta = t - base[:, 1]
    active = score > 0.5
    prior = base[:, 0] > 0.5

    def counts(sel):
        return dict(
            n=int(sel.sum()),
            cross=int(active[sel].sum()),
            becameCross=int((sel & active & ~prior).sum()),
            lostCross=int((sel & ~active & prior).sum()),
            scoreChange=float(np.mean((score - base[:, 0])[sel])),
            absScoreChange=float(np.mean(abs(score - base[:, 0])[sel])),
        )

    return dict(
        clipped=clipped,
        positives=counts(hit),
        controls=counts(~hit),
        brier=float(np.mean((score - hit) ** 2)),
        timeMove50=int((abs(delta[hit]) >= 0.5).sum()),
        meanAbsShift=float(np.mean(abs(delta[hit]))),
        hit=int(np.sum(abs((t - y)[hit]) < 0.5)),
        mae=float(np.mean(abs((t - y)[hit]))),
    )


def run():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    nets = load("cpu")
    groups = ["ciega77", "replica77"]
    inputs = []
    rows = []
    reference = []
    for g in groups:
        x = np.load(HOME / "datos" / f"{g}.npy")
        r = aligned(records(g))
        assert len(x) == len(r)
        inputs.append(x)
        rows += r
        with np.load(HOME / "datos" / f"{g}.npz") as p:
            reference.append(p["p"].mean(1))
    x = np.vstack(inputs)
    y = np.array(
        [
            r["T"] + r["start"] - r["q"]["start"] if r["T"] is not None else -1.0
            for r in rows
        ]
    )
    ordinary = np.array([r["name"] in ("examen", "replica") for r in rows])
    labels = ["original", "gain125", "gain150", "gain150restored"]
    result = {}
    for name, (gain, restore) in zip(
        labels, [(1.0, False), (1.25, False), (1.5, False), (1.5, True)], strict=True
    ):
        modified, clipped = attenuate(x, gain, restore)
        if gain == 1:
            np.testing.assert_array_equal(modified, x)
        p = predict(nets, modified).mean(1)
        values = describe(p)
        if gain == 1:
            baseline = values
            discrepancy = float(abs(p - np.vstack(reference)).max())
            assert discrepancy < 1e-4
            result["max_cpu_v_archive"] = discrepancy
        result[name] = summary(values, baseline, y, clipped)
        flag = (values[:, 0] > 0.5) & (baseline[:, 0] <= 0.5) & (y < 0)
        result[name].update(
            ordinaryControlBecameCross=int(np.sum(flag & ordinary)),
            variantBecameCross=int(np.sum(flag & ~ordinary)),
        )
        print(name, result[name], flush=True)
    (HERE / "Saturacion.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
