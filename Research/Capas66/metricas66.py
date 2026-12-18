"""Evaluar mapas sin reducir el denominador a los casos aceptados por el lector."""

import json
import sys

import numpy as np

from capas66 import NAMES, ROOT, save
from inferir66 import recover
from oraculo66 import target_maps

CUT = np.array([0.5, 0.5, 0.10, 0.25, 0.25, 0.05, 0.02], np.float32)
MODELS = ("foto", "temporal", "cromatico", "conjunto")


def compare(name):
    rows = json.loads((ROOT / f"{name}.json").read_text())
    totals = {key: np.zeros((7, 5)) for key in MODELS}
    positive = {key: [] for key in MODELS}
    matched = {key: [] for key in MODELS}
    fpnull = {key: [] for key in MODELS}
    for j, (seed, models) in enumerate(recover(name)):
        with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as a:
            y = np.stack([target_maps(v) for v in a["y"]])
            g = a["g"]
        batch = rows[6 * j : 6 * j + 6]
        assert len(batch) == 6 and all(r["seed"] == seed for r in batch)
        t = g[0, :, 1]
        exposed = t >= batch[0]["release"]
        frames = np.ones((1, len(t), 7, 1, 1), bool)
        frames[:, :, 4:] = exposed[None, :, None, None, None]
        gt = (y >= CUT[None, None, :, None, None]) & frames
        w = y[:, :, 4]
        n = w.shape[1]
        core = w[3] > 0.25
        significant = (y[:3, :, 6] > 0.02) & core[None] & exposed[None, :, None, None]
        limit = exposed & (t <= 3.0)
        preds = [m for m, q in models]
        preds.append((preds[1] + preds[2]) * 0.5)
        for m, k in zip(preds, MODELS):
            assert m.shape == y.shape and np.isfinite(m).all()
            pred = (m >= CUT[None, None, :, None, None]) & frames
            axes = (0, 1, 3, 4)
            totals[k] += np.stack(
                [
                    (pred & gt).sum(axes),
                    pred.sum(axes),
                    gt.sum(axes),
                    (np.abs(m - y) * gt).sum(axes),
                    ((m - y) ** 2 * frames).sum(axes),
                ],
                axis=-1,
            )
            # Mismo instante y anatomía. Reemplazar perfusión por el control nulo de esa mano.
            null = m[3, :, 6]
            a, b = m[:3, :, 6], null[None, ...]
            if significant.any():
                gap = ((a - b) * significant).sum((1, 2, 3)) / np.maximum(
                    1, significant.sum((1, 2, 3))
                )
                has = significant.any((1, 2, 3))
                matched[k].append(
                    [int((gap[has] > 0.0001).sum()), int(has.sum()), float(gap[has].sum())]
                )
            if (core & limit[:, None, None]).any():
                fpnull[k].append(float((null[core & limit[:, None, None]] > 0.02).mean()))
            # Cambio del mapa al variar solo la sombra en el par detenido.
            positive[k].append(float(abs(m[4, exposed, 6] - m[5, exposed, 6])[core[exposed]].mean()))
    result = {}
    for k, x in totals.items():
        by = {}
        for key, (tp, p, n, err, _) in zip(NAMES, x):
            by[key] = dict(
                dice=float(2 * tp / (p + n)),
                precision=float(tp / p) if p else None,
                recall=float(tp / n),
                positiveMAE=float(err / n),
                truth=int(n),
                predicted=int(p),
            )
        correct, n, delta = np.sum(matched[k], 0)
        result[k] = dict(
            channels=by,
            hands=len(positive[k]),
            better=int(correct),
            pairs=int(n),
            gap=float(delta / n),
            nullActivity=float(np.mean(fpnull[k])),
            shadowDelta=float(np.mean(positive[k])),
        )
        print(
            k,
            [round(v["dice"], 3) for v in by.values()],
            int(correct),
            int(n),
            round(delta / n, 4),
            round(float(np.mean(fpnull[k])), 4),
            flush=True,
        )
    save(ROOT / (name + "-mapas.json"), result)


if __name__ == "__main__":
    compare(sys.argv[1])
