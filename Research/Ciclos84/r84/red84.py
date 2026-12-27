"""Fecha condicional al cruce. No se usa para decidir si ocurrió."""

import torch
from torch import nn
from torch.nn import functional as F


def draw(x, y, n):
    i = torch.randint(len(x), (n,), device=x.device)
    return x[i], y[i]


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        self.register_buffer("grid", 0.5 + 0.25 * torch.arange(38))
        self.input = nn.Sequential(
            nn.Linear(37, 48), nn.LayerNorm(48), nn.SiLU(), nn.Dropout(0.07)
        )
        self.gru = nn.GRU(48, 40, bidirectional=True, batch_first=True)
        self.head = nn.Sequential(nn.Linear(80, 36), nn.SiLU(), nn.Linear(36, 3))

    def forward(self, x):
        if self.family in (1, 3):
            # Retirar el reloj absoluto y redistribuir la evidencia sobre la ventana.
            x = x.clone()
            x[:, :, 13] = 0
        h = self.input(x)
        z = self.head(self.gru(h)[0])
        p = z[..., 0].softmax(-1)
        t = self.grid + 0.125 * z[..., 1].tanh()
        confidence = (p * z[..., 2]).sum(1)
        return p, t, confidence


def loss(net, x, y):
    valid, goal = y[:, :2].unbind(1)
    p, t, c = net(x)
    distance = net.grid - goal[:, None]
    soft = (-0.5 * (distance / 0.27) ** 2).softmax(1)
    ce = -(soft * p.clamp_min(1e-8).log()).sum(1)
    ordinal = (p.cumsum(1) - soft.cumsum(1)).square().sum(1) * 0.25
    err = (p * (t - goal[:, None]).abs()).sum(1)
    loss = (
        ce + 0.25 * err + ordinal
        if net.family < 2
        else 0.45 * ce + 0.20 * err + 2.0 * ordinal
    )
    weight = valid * (1 + 0.45 * (goal > 6))
    return (loss * weight).sum() / weight.sum().clamp_min(
        1
    ) + 0.15 * F.binary_cross_entropy_with_logits(c, valid)
