"""Reloj y puntuaciones de cruce sin etiquetas ni parámetros de la simulación."""

import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
import torch

from train471 import Model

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
def predict(x):
    if (
        x.ndim != 3
        or x.shape[1:] != (19, 124)
        or not len(x)
        or not np.isfinite(x).all()
    ):
        raise ValueError("Perfiles esperados de 19 por 124")
    out = []
    t = load(0).grid
    for batch in torch.from_numpy(x.astype("f")).split(128):
        heads, states = zip(*(load(i)(batch) for i in range(16)))
        a = torch.stack(heads)
        s = torch.stack(states)
        curves = s.mean(0)
        prob = a[:, :, :3].sigmoid()
        dist = a[:, :, 5:].softmax(2).mean(0)
        for i in range(len(batch)):
            arms = prob[:, i].reshape(4, 4, 3).mean(1)
            event, stop, late = prob[:, i].mean(0).tolist()
            support = batch[i, :, 122].mean().item()
            p = dist[i]
            cdf = p.cumsum(0)
            q = curves[i, 0].sigmoid()
            item = dict(
                event=event,
                stop=stop,
                late=late,
                support=support,
                lateSD=prob[:, i, 2].std().item(),
                point=6 + a[:, i, 3].mean().item(),
                pointSD=a[:, i, 3].std().item(),
                median=t[torch.searchsorted(cdf, 0.5).clamp(max=36)].item(),
                mass8=p[t >= 8].sum().item(),
                end=q[-3:].mean().item(),
                at8=q[15].item(),
                margin8=a[8:, i, 4].mean().item() / 10,
                recovery=curves[i, 1].tolist(),
                sensitivity=abs(arms[0, 0] - arms[1, 0]).item(),
            )
            for label, v in zip(["base", "light", "boundary", "joint"], arms):
                item[label] = v[0].item()
                item[label + "Late"] = v[2].item()
            out.append(item)
    return out
