"""Tiempo condicionado, perfil de déficit y evidencia de cruce. Entrenamiento por identidad."""

from functools import lru_cache

import numpy as np
import torch
from red345 import restore
from tejido343 import GRID
from torch.nn import functional as F

from banco348 import HERE
from perfil350 import channels

GROUPS = ("directa", "forma", "pareada", "fisica")
SEEDS = (35001, 35002, 35003)


def mean(values, mask):
    return (values * mask).sum() / mask.sum().clamp(min=1)


def huber(y, target, beta=0.22):
    return F.smooth_l1_loss(y, target, reduction="none", beta=beta)


def paired_loss(p, x):
    # Grupo de siete indivisible. Las etiquetas se consultan solo en entrenamiento.
    v = x["valid"].view(-1, 7)
    t = p["clock"].view(-1, 7)
    u = p["state"].view(-1, 7)
    ref = x["truth"].view(-1, 7)
    same = v[:, 0:4:2] & v[:, 1:4:2]
    amp = mean(huber(t[:, ::2][:, :2], t[:, 1:4:2]), same)
    mask = v[:, :2] & v[:, 2:4]
    delta = t[:, 2:4] - t[:, :2]
    diff = ref[:, 2:4] - ref[:, :2]
    sensitivity = mean(huber(delta, diff), mask)
    align = mean(huber(u[:, 0:6:2], u[:, 1:6:2]), v[:, 0:6:2] & v[:, 1:6:2])
    rank = mean(F.softplus(u[:, 4:6] - u[:, :2]), v[:, 4:6] & v[:, :2])
    return 0.30 * amp + 0.28 * sensitivity + 0.045 * align + 0.23 * rank


def loss(p, x, paired):
    y = x["truth"]
    active = x["valid"] & (y > 0)
    valid = x["valid"]
    slots = torch.arange(len(y)) % 7
    null = slots == 6
    grid = torch.tensor(GRID, dtype=y.dtype)
    # Se estima la duración completa desde la retirada. La forma se alinea al inicio detectado.
    values = torch.sigmoid((y[:, None] - grid) / 0.13)
    cross = F.binary_cross_entropy_with_logits(
        p["early"], values, reduction="none"
    ).mean(1)
    timing = mean(huber(p["clock"], y) + cross, active)
    target = (x["target"].clamp(0, 1) * 15).log1p() / np.log(16)
    curve = mean(huber(p["d"], target, 0.10).mean(1), valid)
    # Error por caso, aislando la supervisión del reloj para evitar sesgo por optimismo.
    uncertainty = F.softplus(p["o"].mean(1))
    deviation = mean(huber(uncertainty, abs(p["clock"].detach() - y), 0.3), active)
    state = F.binary_cross_entropy_with_logits(
        p["state"], active.float(), reduction="none"
    )
    event = (
        0.5 * mean(state, active)
        + 0.5 * mean(state, valid & (y < 0) & ~null)
        + 0.17 * mean(state, valid & null)
    )
    result = timing + 1.1 * curve + 0.16 * deviation + 0.72 * event
    return result + paired_loss(p, x) if paired else result


@lru_cache
def models(name):
    torch.set_num_threads(1)
    return [restore(HERE / "pesos" / f"{name}{s}.npz") for s in SEEDS]


@torch.inference_mode()
def infer(z, name):
    x = torch.tensor(channels(z, name), dtype=torch.float32)
    allp = []
    for net in models(name):
        p = net(x)
        allp.append(
            {
                "t": p["clock"].numpy(),
                "score": p["state"].numpy(),
                "error": F.softplus(p["o"].mean(1)).numpy(),
                "deficit": (np.exp(p["d"].clamp(0, 1).numpy() * np.log(16)) - 1) / 15,
            }
        )
    return {k: np.stack([d[k] for d in allp]) for k in allp[0]}


def ensemble(z, all_models=True):
    groups = GROUPS if all_models else GROUPS[2:]
    preds = {g: infer(z, g) for g in groups}
    joint = {
        k: np.concatenate([preds[g][k] for g in GROUPS[2:]]) for k in preds["fisica"]
    }
    out = {k: v.mean(0) for k, v in joint.items()}
    out["disp"] = joint["t"].std(0)
    out["minScore"] = joint["score"].min(0)
    for name, d in preds.items():
        out[name] = d["t"].mean(0)
    return out
