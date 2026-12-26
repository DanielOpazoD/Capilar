"""Aprender el adelanto que induce la adaptación de la cámara en el reloj 615."""

from functools import lru_cache

import numpy as np
import torch
from torch import nn

from geometria614 import describe
from inferir616 import HERE, network


@torch.no_grad()
def fingerprints(z, q, pos, device="cpu"):
    # El modelo solo recibe la toma que intenta medir. Ningún par al inferir.
    x = describe(
        *[torch.as_tensor(a, dtype=torch.float32, device=device) for a in (z, q, pos)]
    )
    out = [network(i, device)(x) for i in (1, 2, 3)]
    return compact_signal(x, out).cpu().numpy()


@torch.no_grad()
def compact_signal(x, out):
    t = torch.stack([o[2] for o in out], 1)
    prob = torch.stack([o[1].softmax(1) for o in out], 1).mean(1)
    avg = t.mean(1)
    phase = torch.stack([o[3] for o in out], 1).mean(1)
    color = torch.stack([o[4] for o in out], 1).mean(1)
    # Buscar sobrecorrección al final en la dirección del blanqueamiento inicial.
    start = x[:, :1, 0]
    signal = x[:, :, 0] * start / (start.square() + 0.01)
    norm = color * color[:, :1] / (color[:, :1].square() + 0.01)
    projected = x[:, :, 77]
    gap = projected + phase - 1
    intensity = (x[:, :, 2] * x[:, :1, 2]) / (0.03 + x[:, :1, 2].square())
    optical = torch.stack(
        (
            signal,
            norm,
            projected,
            gap,
            intensity,
            phase,
            signal - projected,
            x[:, :, 78],
            x[:, :, 24],
            x[:, :, 26],
            x[:, :, 44:47].norm(dim=2),
            x[:, :, 84:].abs().mean(2),
            x[:, :, 74:76].norm(dim=2),
        ),
        2,
    ).clamp(-3, 3)
    # Diez ventanas temporales, complementadas con un promedio junto al cruce.
    bins = optical[:, 1:].reshape(len(x), 10, 10, -1).mean(2)
    near = (prob[:, :, None] * optical).sum(1)
    compact = torch.stack(
        (avg, t.std(1, unbiased=False), start[:, 0], prob.max(1).values), 1
    )
    x = torch.cat((compact, near, bins.flatten(1)), 1)
    return x


class Adaptation(nn.Module):
    def __init__(self, channels):
        super().__init__()
        self.model = nn.Sequential(
            nn.Linear(channels, 96),
            nn.SiLU(),
            nn.Dropout(0.15),
            nn.Linear(96, 48),
            nn.SiLU(),
            nn.Linear(48, 2),
        )

    def forward(self, x):
        return self.model(x)


@lru_cache(None)
def weights():
    with np.load(HERE / "Camara619.npz", allow_pickle=False) as f:
        mu, scale = f["mu"], f["scale"]
        nets = []
        for i in range(4):
            net = Adaptation(len(mu))
            net.load_state_dict(
                {k: torch.from_numpy(f[f"{i}.{k}"]) for k in net.state_dict()}
            )
            nets.append(net.eval())
    return mu, scale, nets


@torch.no_grad()
def correction(features):
    mu, scale, nets = weights()
    a = torch.as_tensor(((features - mu) / scale).clip(-5, 5), dtype=torch.float32)
    pair = torch.stack([net(a) for net in nets], 1)
    likelihood = torch.sigmoid(pair[:, :, 0]).mean(1)
    amount = pair[:, :, 1].mean(1) - pair[:, :, 1].std(1, unbiased=False) * 0.5
    return likelihood.numpy(), amount.numpy()


def adjust(d, features, broad=False):
    """Devuelve un reloj más tardío o se abstiene. Jamás recupera un rechazo."""
    p, shift = correction(features)
    a, b = (0.60, 0.9) if broad else (0.88, 0.98)
    effort = ((p - a) / (b - a)).clip(0, 1)
    value = d + effort * shift.clip(0, 0.55)
    return np.where((value > 0) & (value <= 8), value, np.nan)


def partial(d, features):
    """620 amortigua el adelanto estimado para el reloj espacial al corregir 618."""
    p, shift = correction(features)
    effort = ((p - 0.94) / (0.995 - 0.94)).clip(0, 1)
    value = d + effort * (0.5 * shift).clip(0, 0.30)
    return np.where((value > 0) & (value <= 8), value, np.nan)
