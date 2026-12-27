"""Reloj y puntuaciones de cruce sin etiquetas ni parámetros de la simulación."""

import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
import torch

from train477 import Model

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
        or not np.isfinite(x).all()
        or len(x) == 0
    ):
        raise ValueError("Se esperaban matrices finitas de 19 x 124")
    result = []
    for batch in torch.from_numpy(x.astype("f")).split(96):
        a, z, lossmap = map(torch.stack, zip(*(load(i)(batch) for i in range(16))))
        dist = lossmap.sigmoid().mean(0)
        scores = a.sigmoid()
        curve = z[:, :, 0].sigmoid()
        for i in range(len(batch)):
            v = scores[:, i]
            event = v[:, 0]
            late = v[:, 2]
            time = a[:, i, 3] + 7
            c = curve[:, i].mean(0)
            m = dist[i]
            rec = z[:, i, 1].mean(0)
            ok = batch[i, -8:, 3:100:4].sum(0) >= 4
            loss = m[ok].mean().item() if ok.any() else None
            r = dict(
                event=event.mean().item(),
                eventSD=event.std().item(),
                late=late.mean().item(),
                lateSD=late.std().item(),
                point=time.mean().item(),
                spread=time.std().item(),
                stop=v[:, 1].mean().item(),
                censored=v[:, 5].mean().item(),
                margin=a[:, i, 4].mean().item() / 10,
                above8=c[15].item(),
                end=c[-1].item(),
                recovery=rec.tolist(),
                residual=(1 - rec[-1]).item(),
                support=ok.float().mean().item(),
                loss=loss,
                regional=[
                    round(float(w), 5) if k else None
                    for w, k in zip(m, ok, strict=True)
                ],
            )
            for j, k in enumerate(["base", "pairs", "slow", "joint"]):
                sub = slice(4 * j, 4 * j + 4)
                r[k] = event[sub].mean().item()
                r[k + "Late"] = late[sub].mean().item()
            result.append(r)
    return result
