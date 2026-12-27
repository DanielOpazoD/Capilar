"""Inferencia aislada y contrafactual pasivo. No importa el simulador ni el diagnóstico."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from observacion576 import PLANE

from red609 import Restorer

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos608"
PESOS = HERE / "nube/pesos"
ARMS = (1, 2, 3)


@lru_cache(None)
def model(i, device="cpu"):
    if i not in (0, *ARMS):
        raise ValueError("Variante desconocida")
    src = PESOS / f"color{i}.npz"
    meta = json.loads(src.with_suffix(".json").read_text())
    if (
        meta["index"] != i
        or hashlib.sha256(src.read_bytes()).hexdigest() != meta["sha256"]
    ):
        raise ValueError("Los pesos no corresponden al entrenamiento")
    net = Restorer()
    with np.load(src, allow_pickle=False) as weights:
        net.load_state_dict(
            {k: torch.from_numpy(weights[k]) for k in weights.files}, strict=True
        )
    return net.to(device).eval()


def optics(z):
    """Color medido y extrapolación afín mediante testigos exteriores."""
    z = z[:, 20:]
    raw = z[:, :, :13]
    return raw, raw - PLANE.astype("f") @ z[:, :, 13:]


def projection(color):
    # Cuánta palidez queda en el eje inicial de cada zona, ponderada por energía.
    anchor = color[:, :1]
    energy = np.sum(anchor**2, axis=(2, 3))
    # Sin señal inicial no hay evidencia de avance. Nunca inventar un cruce en t=0.
    recovery = 1.0 - (color * anchor).sum((2, 3)) / np.maximum(energy, 0.001)
    return np.where(energy >= 0.001, recovery, 0.0)


def crossing(level):
    """Primer paso por 0,90 sostenido durante 3 muestras. 10,1 significa sin paso."""
    above = level >= 0.90
    valid = above[:, :-2] & above[:, 1:-1] & above[:, 2:]
    k = np.argmax(valid, axis=1)
    idx = np.arange(len(k))
    a = level[idx, (k - 1).clip(0)]
    b = level[idx, k]
    offset = np.minimum(1.0, np.maximum(0.0, (b - 0.9) / np.maximum(b - a, 1e-7)))
    return np.where(valid.any(1), np.maximum(0, k - offset) * 0.1, 10.1)


@torch.no_grad()
def restore(z, q, pos, ablation=False, device="cpu"):
    inputs = [
        torch.from_numpy(np.ascontiguousarray(a, dtype=np.float32)).to(device)
        for a in (z, q, pos)
    ]
    predictions = [[v.cpu().numpy() for v in model(i, device)(*inputs)] for i in ARMS]
    color, curve, logits, dt = [np.stack(x, axis=1) for x in zip(*predictions)]
    clean = color.mean(1)
    phase = curve.mean(1)
    # Indicadores, no probabilidades clínicas. Solo se usan las tres redes de color.
    features = {
        "score": logits[:, :, 0].mean(1),
        "minscore": logits[:, :, 0].min(1),
        "presence": logits[:, :, 1].mean(1),
        "mixed": logits[:, :, 2].mean(1),
        "spread": logits[:, :, 0].std(1),
        "time": dt.mean(1),
        "sd": dt.std(1),
        "path": crossing(phase),
        "color": crossing(projection(clean)),
        "late": phase[:, 90:].mean(1),
        "amplitude": np.linalg.norm(clean[:, 0].mean(1), axis=1),
        "residual": projection(clean)[:, 90:].mean(1),
        "uncertainty": color.std(1).mean((1, 2, 3)),
    }
    if not all(np.isfinite(v).all() for v in features.values()):
        raise ValueError("Predicción no finita")
    out = {"red": clean}
    if ablation:
        ref = model(0, device)(*inputs)
        out.update(sinColor=ref[0].cpu().numpy(), conColor=color[:, 0])
        features.update(
            ablacion0=ref[3].cpu().numpy(),
            ablacion1=dt[:, 0],
            logit0=ref[2][:, 0].cpu().numpy(),
            logit1=logits[:, 0, 0],
        )
    return features, out
