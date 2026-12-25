"""Comprobación opcional del comparador en Apple Silicon, manteniendo la lógica de 582."""

import sys
from functools import lru_cache

import inferir577
import numpy as np
import torch
from torch.nn.functional import softplus

from comparar590 import WORK, baseline


@lru_cache(None)
def gpu(i):
    return inferir577.load(i).to("mps")


@torch.inference_mode()
def predict(x, arm):
    n = 101 if arm % 2 else 81
    out = []
    for group in torch.as_tensor(x[:, :n], dtype=torch.float32).split(128):
        obs = inferir577.features(group, arm).to("mps")
        results = [gpu(i)(obs) for i in range(arm * 4, arm * 4 + 4)]
        pred = []
        for a, b in results:
            f, p = a.cpu(), b.cpu()
            pred.append(
                torch.cat(
                    [
                        f[:, :8].softmax(1),
                        5 + f[:, 8:9],
                        softplus(f[:, 9:10]),
                        f[:, 10:11].sigmoid(),
                        p[:, 80:81].sigmoid(),
                        p[:, -1:].sigmoid(),
                    ],
                    1,
                )
            )
        out.append(torch.stack(pred, 1).numpy())
    return np.concatenate(out).astype(float)


def compare(name):
    with np.load(WORK / f"{name}_x.npz") as f:
        t, c = baseline(f["x"], f["largo"])
    path = WORK / f"{name}_base.npz"
    if path.exists():
        with np.load(path) as cpu:
            np.testing.assert_array_equal(c, cpu["conf582"])
            np.testing.assert_allclose(t, cpu["c582"], atol=0.0001, equal_nan=True)
    np.savez(WORK / f"{name}_metal.npz", c582=t, conf582=c)
    print(name, len(c), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    inferir577.predict = predict
    for s in sys.argv[1:]:
        compare(s)
