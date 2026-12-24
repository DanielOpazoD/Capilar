"""Reloj y puntuaciones de cruce sin etiquetas ni parámetros de la simulación."""

import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
import torch

from train483 import Model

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


ARMS = ("temporal", "dual", "duel", "warp")


@torch.inference_mode()
def predict(x):
    if (
        x.ndim != 3
        or x.shape[1:] != (19, 372)
        or not len(x)
        or not np.isfinite(x).all()
    ):
        raise ValueError("Se esperaban observaciones finitas de 19 x 372")
    result = []
    for batch in torch.from_numpy(x.astype("f")).split(96):
        a, z = map(torch.stack, zip(*(load(i)(batch) for i in range(16))))
        scores = a.sigmoid()
        curves = z[:, :, :2].sigmoid().mean(0)
        for i in range(len(batch)):
            v = scores[:, i]
            event = v[:, 0]
            time = a[:, i, 3] + 8
            # Dos cabezas condicionadas a que efectivamente exista cruce.
            late = (v[:, 2] + v[:, 6 + 8]) * 0.5
            c = curves[i, 0]
            r = dict(
                event=event.mean().item(),
                eventSD=event.std().item(),
                stop=v[:, 1].mean().item(),
                point=time.mean().item(),
                spread=time.std().item(),
                late=late.mean().item(),
                lateSD=late.std().item(),
                margin8=a[:, i, 4].mean().item() / 20,
                endMargin=a[:, i, 5].mean().item() / 20,
                at8=c[30].item(),
                end=c[-1].item(),
                end80=curves[i, 1, -1].item(),
                ordinal=v[:, 6:].mean(0).tolist(),
                recovery=z[:, i, 2].mean(0).tolist(),
            )
            for j, k in enumerate(ARMS):
                sub = slice(j * 4, j * 4 + 4)
                r[k] = event[sub].mean().item()
                r[k + "Late"] = late[sub].mean().item()
                r[k + "Time"] = time[sub].mean().item()
            result.append(r)
    return result
