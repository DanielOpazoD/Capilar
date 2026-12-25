"""Extraer las predicciones de 588B congelado. Las decisiones usan el veto de testigos."""

import os
import sys
from copy import deepcopy
from functools import lru_cache

import numpy as np
import torch
from decision588 import hybrid
from fotometria587 import gauges
from inferir585 import load
from referencia588b import veto
from torch.nn.functional import softplus
from train585 import features

from banco596 import WORK

DEVICE = os.environ.get("CAPILAR_597", "cpu")
torch.set_num_threads(1 if DEVICE == "mps" else 2)


@lru_cache(None)
def frozen(i):
    # Module.to mueve los parámetros en el objeto original. El lector 588B
    # conserva su caché en CPU al alternar los dos lectores en el mismo proceso.
    model = load(i)
    return model if DEVICE == "cpu" else deepcopy(model).to(DEVICE)


@torch.inference_mode()
def teach(luz, brillo):
    n = len(luz)
    ps = np.zeros((n, 4, 4, 13))
    paths = np.zeros((n, 101))
    for j in range(0, n, 192):
        block = torch.tensor(luz[j : j + 192], dtype=torch.float32)
        for arm in (2, 3):
            f = features(block, arm).to(DEVICE)
            outputs = [frozen(i)(f) for i in range(arm * 4, arm * 4 + 4)]
            for r, (u, v) in enumerate(outputs):
                t = u.cpu()
                y = v.cpu().sigmoid()
                paths[j : j + len(block)] += y.numpy() / 8
                ps[j : j + len(block), arm, r] = torch.cat(
                    [
                        t[:, :8].softmax(1),
                        5 + t[:, 8:9],
                        softplus(t[:, 9:10]),
                        t[:, 10:11].sigmoid(),
                        y[:, 80:81],
                        y[:, -1:],
                    ],
                    1,
                ).numpy()
    pred = hybrid(gauges(luz, brillo), ps)
    rejected = veto(luz, brillo)[0]
    accepted = np.isfinite(pred["c588"]) & ~rejected
    # Una abstención tiene tiempo ausente. No se usa como una etiqueta negativa.
    t = np.where(accepted, pred["c588"], 0.0)
    sigma = np.clip(np.nan_to_num(pred["sigma"], nan=1.0), 0, 1)
    return np.c_[paths, pred["indice"], accepted, t, sigma, rejected].astype("f")


def save(name):
    with np.load(WORK / f"{name}.npz") as f:
        light = f["light"]
        bright = f["bright"]
    chunks = []
    for j in range(0, len(light), 1536):
        v = teach(light[j : j + 1536], bright[j : j + 1536])
        assert np.isfinite(v).all() and v.shape[1] == 106
        chunks.append(v)
        print(name, j + len(v), flush=True)
    np.save(WORK / f"{name}_588b.npy", np.concatenate(chunks))


if __name__ == "__main__":
    for k in sys.argv[1:]:
        save(k)
