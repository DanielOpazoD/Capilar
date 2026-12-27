"""Reloj y puntuaciones de cruce sin etiquetas ni parámetros de la simulación."""

import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
import torch

from train489 import Model, moments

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


ARMS = ("level", "delta", "paired", "warp")


@torch.inference_mode()
def predict(x):
    if (
        x.ndim != 3
        or x.shape[1:] != (19, 372)
        or not len(x)
        or not np.isfinite(x).all()
    ):
        raise ValueError("Se esperaban observaciones finitas de 19 x 372")
    out = []
    bins = load(0).bins
    for batch in torch.from_numpy(x.astype("f")).split(64):
        a, z = map(torch.stack, zip(*(load(i)(batch) for i in range(16))))
        p, mass, point, early = moments(a.flatten(0, 1), bins)
        p = p.reshape(16, len(batch), -1)
        mass, point, early = (v.reshape(16, -1) for v in (mass, point, early))
        angles = a[:, :, :3].sigmoid()
        late = (mass + angles[:, :, 2]) / 2
        curve = z[:, :, 0].sigmoid()
        for i in range(len(batch)):
            event = angles[:, i, 0]
            c = curve[:, i].mean(0)
            w = p[:, i].mean(0)
            cum = w.cumsum(0)
            before = w[:60] / w[:60].sum().clamp_min(1e-8)

            def quantile(q):
                j = int((cum < q).sum())
                return bins[min(j, len(bins) - 1)].item()

            row = dict(
                event=event.mean().item(),
                eventSD=event.std().item(),
                stop=angles[:, i, 1].mean().item(),
                late=late[:, i].mean().item(),
                lateSD=late[:, i].std().item(),
                mass=mass[:, i].mean().item(),
                point=point[:, i].mean().item(),
                spread=point[:, i].std().item(),
                before=(before * bins[:60]).sum().item(),
                beforeSD=early[:, i].std().item(),
                q10=quantile(0.10),
                median=quantile(0.50),
                q90=quantile(0.90),
                margin8=a[:, i, 3].mean().item() / 20,
                endMargin=a[:, i, 4].mean().item() / 20,
                advance=a[:, i, 5].mean().item() / 25,
                end=c[-1].item(),
                at8=c[30].item(),
                endLow=curve[:, i, -1].quantile(0.10).item(),
                recovery=z[:, i, 2].mean(0).tolist(),
                cdf=cum.tolist(),
            )
            for j, key in enumerate(ARMS):
                sub = slice(j * 4, j * 4 + 4)
                row[key] = event[sub].mean().item()
                row[key + "Late"] = late[sub, i].mean().item()
                row[key + "Time"] = point[sub, i].mean().item()
            out.append(row)
    return out
