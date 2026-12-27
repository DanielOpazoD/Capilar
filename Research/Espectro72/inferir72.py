"""Cómputo de las nueve lecturas sin etiquetas. Se reciben únicamente características observables."""

import json

import numpy as np
import torch
from capas66 import sha

from banco72 import HERE
from red72 import Net


def load(device="cpu", folder=HERE):
    meta = json.loads((folder / "Entrenamiento.json").read_text())
    models = []
    for i, row in enumerate(meta):
        p = folder / f"pesos/color{i}.npz"
        if sha(p) != row["sha256"] or sha(HERE / "red72.py") != row["model"] or i != row["index"]:
            raise ValueError("Los pesos y el modelo no coinciden.")
        net = Net(i)
        with np.load(p, allow_pickle=False) as f:
            net.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()}, strict=True)
        models.append(net.to(device).eval())
    if len(models) != 9:
        raise ValueError("Falta un modelo.")
    return models


@torch.inference_mode()
def predict(nets, x):
    if x.shape[1:] != (38, 13, 24) or not np.isfinite(x).all():
        raise ValueError("Sensores incompatibles")
    device = next(nets[0].parameters()).device
    data = torch.from_numpy(np.ascontiguousarray(x, dtype="f")).to(device)
    outputs = [net(data) for net in nets]
    rows = [{} for _ in data]
    for k, tensors in zip(
        ("z", "d", "t", "m", "curve", "local", "amp"), zip(*outputs, strict=True), strict=True
    ):
        if k in ("curve", "local", "amp"):
            continue
        y = torch.stack(tensors, 1).cpu().numpy().astype(float)
        if not np.isfinite(y).all():
            raise ValueError("Salida no finita")
        for row, val in zip(rows, y, strict=True):
            row[k] = val.reshape(3, 3, *val.shape[1:]).tolist()
    return rows
