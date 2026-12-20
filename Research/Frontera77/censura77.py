"""Paired stress test. The full movie supplies tracks, so this is not online inference."""

import torch
import json
import numpy as np
from rasgos77 import records, aligned, HOME, HERE, GRID, describe
from modelo77 import CAL
from inferir77 import load, predict


def experiment():
    torch.set_num_threads(3)
    models = load()
    ids = []
    obs = []
    for g in CAL:
        data = np.load(HOME / "datos" / (g + ".npy"))
        for r in aligned(records(g)):
            if r["T"] and r["T"] <= 6 and r["76"]["valid"]:
                ids.append(r["T"] + r["start"] - r["q"]["start"])
                obs.append(data[r["index"]])
    y = np.array(ids)
    x = np.stack(obs)

    def evaluate(x):
        prob = predict(models, x).mean(1)
        a = describe(prob)
        return a[:, 1], a[:, 0]

    ref, base = evaluate(x)
    result = {}

    def report(k, x):
        t, p = evaluate(x)
        result[k] = dict(
            n=len(y),
            bias=float(np.mean(t - y)),
            mae=float(np.abs(t - y).mean()),
            prob=float(p.mean()),
            shift=float(np.mean(t - ref)),
            moved=int(sum(abs(t - ref) >= 0.5)),
        )

    report("original", x)
    for extra in [0, 0.5, 1.0, 2.0, 3.0]:
        v = x.copy()
        for u, t in zip(v, y, strict=True):
            end = np.searchsorted(GRID, t + extra, side="right")
            assert 0 < end < len(GRID)
            u[end:] = u[end - 1]
        report(str(extra), v)
    for alpha in (0.64, 0.50):
        v = x.copy()
        v[..., :12] *= alpha
        v[..., 18:20] *= alpha
        report("contraste" + str(alpha), v)
    (HERE / "Censura.json").write_text(json.dumps(result, indent=1, allow_nan=False))


if __name__ == "__main__":
    experiment()
