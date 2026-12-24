"""Reloj y puntuaciones de cruce sin etiquetas ni parámetros de la simulación."""

import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
import torch

from train464 import Model

HERE = Path(__file__).resolve().parent
FOLDER = HERE / "nube/pesos"


@lru_cache
def load(i):
    model = Model(i // 4)
    file = FOLDER / f"color{i}.npz"
    meta = json.loads(file.with_suffix(".json").read_text())
    if meta["index"] != i or meta["sha256"] != sha256(file.read_bytes()).hexdigest():
        raise ValueError("Pesos no verificados")
    with np.load(file, allow_pickle=False) as f:
        model.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
    return model.eval()


@torch.inference_mode()
@torch.backends.nnpack.flags(enabled=False)
def predict(x):
    if (
        x.ndim != 3
        or x.shape[1:] != (38, 124)
        or not len(x)
        or not np.isfinite(x).all()
    ):
        raise ValueError("Se requieren 38 ventanas de 124 observaciones por toma")
    signals = []
    grid = load(0).grid
    for batch in torch.from_numpy(x.astype("f")).split(96):
        raw, local = zip(*(load(i)(batch) for i in range(16)))
        a = torch.stack(raw)
        z = torch.stack(local)
        p = a.mean(0)
        dist = a[:, :, 8:].softmax(-1).mean(0)
        curves = z[:, :, :5].mean(0).sigmoid()
        for j in range(len(batch)):
            q = curves[j, 3]
            v = p[j]
            probs = dist[j]
            cdf = probs.cumsum(0)

            def quantile(alpha):
                return grid[torch.searchsorted(cdf, alpha).clamp(max=37)].item()

            r = dict(
                cross=v[0].sigmoid().item(),
                stop=v[1].sigmoid().item(),
                late=v[2].sigmoid().item(),
                point=6 + v[3].item(),
                error=torch.exp(v[4]).item() / 12,
                loss=v[5].sigmoid().item(),
                ambiguity=v[7].sigmoid().item(),
                high=v[6].sigmoid().item(),
                q10=quantile(0.10),
                median=quantile(0.50),
                q90=quantile(0.90),
                mean=(probs * grid).sum().item(),
                dev=a[:, j, 3].std().item(),
                mass8=probs[grid >= 8].sum().item(),
                end=q[-3:].mean().item(),
                gain=(q[-3:].mean() - q[16:19].mean()).item(),
                tail95=curves[j, 4, -3:].mean().item(),
                survival=0.5
                + 0.25
                * (1 - (q[:-1] / q[-1].clamp_min(0.01)).clamp(0, 1)).sum().item(),
            )
            for arm, name in enumerate(["base", "signal", "margin", "joint"]):
                s = a[arm * 4 : arm * 4 + 4, j].mean(0)
                r[name] = s[0].sigmoid().item()
                r[name + "Time"] = 6 + s[3].item()
            signals.append(r)
    return signals
