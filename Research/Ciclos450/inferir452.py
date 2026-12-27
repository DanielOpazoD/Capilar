"""Reloj y puntuaciones de cruce sin etiquetas ni parámetros de la simulación."""

import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
import torch

from train452 import Model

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
    for batch in torch.from_numpy(x.astype("f")).split(128):
        raw, q, curves = zip(*(load(i)(batch) for i in range(16)))
        a = torch.stack(raw)
        scores = a.mean(0)[:, :3].sigmoid()
        qq = torch.stack(q).mean(0).sigmoid()
        paths = torch.stack(curves).mean(0).sigmoid()
        cross = paths[:, 5]
        dist = a[:, :, 4:].softmax(-1).mean(0)
        # Ventana de cuatro celdas de 250 ms. Centro entre celdas para evitar empates a 500 ms.
        mass = dist.unfold(1, 4, 1).sum(-1)
        best = mass.argmax(1)
        for j in range(len(batch)):
            row = dict(zip(("cross", "partial", "late"), scores[j].tolist()))
            row.update(
                quality=qq[j].item(),
                time=6 + a[:, j, 3].mean().item(),
                dev=a[:, j, 3].std().item(),
                end=cross[j, -3:].mean().item(),
                gain=(cross[j, -3:].mean() - cross[j, 16:19].mean()).item(),
                after=paths[j, 6, -3:].mean().item(),
                before=paths[j, 4, -3:].mean().item(),
                p8=dist[j, grid >= 8].sum().item(),
                mean=(dist[j] * grid).sum().item(),
                window=0.875 + 0.25 * best[j].item(),
                mass=mass[j].max().item(),
            )
            for k, name in enumerate(("global", "experts", "paired", "contrast")):
                block = a[4 * k : 4 * k + 4, j].mean(0)
                row[name] = block[0].sigmoid().item()
                row[name + "Time"] = 6 + block[3].item()
            signals.append(row)
    return signals
