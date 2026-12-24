"""Reloj y puntuaciones de cruce sin etiquetas ni parámetros de la simulación."""

import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
import torch

from train448 import Model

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
    for batch in torch.from_numpy(x.astype("f")).split(128):
        raw, curves = zip(*(load(i)(batch) for i in range(16)))
        a = torch.stack(raw)
        pooled = a.mean(0)
        scores = pooled[:, :4].sigmoid()
        paths = torch.stack(curves[8:]).mean(0).sigmoid()
        cross = paths[:, 6]
        # Integral del tiempo residual condicionado a que se observa un cruce.
        reach = cross[:, -1].clamp_min(0.01)
        timing = 0.5 + 0.25 * (1 - (cross[:, :-1] / reach[:, None]).clamp(0, 1)).sum(1)
        for j in range(len(batch)):
            row = dict(zip(("cross", "long", "partial", "short"), scores[j].tolist()))
            row.update(
                time=6 + pooled[j, 4].item(),
                before=6 + pooled[j, 5].item(),
                dev=a[:, j, 4].std().item(),
                trace=timing[j].item(),
                end=cross[j, -3:].mean().item(),
                after=paths[j, 7, -3:].mean().item(),
                gain=(cross[j, -3:].mean() - cross[j, 16:19].mean()).item(),
            )
            for k, name in enumerate(("direct", "single", "multi", "paired")):
                block = a[k * 4 : k * 4 + 4, j].mean(0)
                row[name] = block[0].sigmoid().item()
                row[name + "Time"] = 6 + block[4].item()
            signals.append(row)
    return signals
