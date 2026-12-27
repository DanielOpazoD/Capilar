"""Entrenamiento por pares de estados rivales. Inferencia sobre un solo video."""

import torch
from torch import nn
import torch.nn.functional as F


def draw(x, y, n):
    i = torch.randint(len(x), (n // 2,), device=x.device)
    j = y[i, 84].long()
    k = torch.cat([i, j])
    return x[k], y[k]


class Block(nn.Module):
    def __init__(self, w, d):
        super().__init__()
        self.stack = nn.Sequential(
            nn.BatchNorm1d(w),
            nn.Conv1d(w, w, 3, padding=d, dilation=d),
            nn.SiLU(),
            nn.Dropout(0.12),
            nn.Conv1d(w, w, 1),
        )

    def forward(self, x):
        return x + self.stack(x)


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        w = 48
        self.body = nn.Sequential(
            nn.BatchNorm1d(133),
            nn.Conv1d(133, w, 1),
            *[Block(w, d) for d in [1, 2, 4, 8]],
            nn.BatchNorm1d(w),
            nn.SiLU(),
        )
        self.curves = nn.Conv1d(w, 3, 1)
        self.cls = nn.Sequential(
            nn.Linear(w * 4, 48), nn.SiLU(), nn.Dropout(0.2), nn.Linear(48, 6)
        )

    def forward(self, x):
        z = x.transpose(1, 2)
        j = self.family
        # Keep a family without 83 and a family without per-zone optics.
        if j == 1:
            z = torch.cat([z[:, :96], z[:, 96:] * 0], 1)
        if j == 2:
            z = torch.cat([z[:, :65] * 0, z[:, 65:]], 1)
        if j == 3:
            z = torch.cat([z[:, :96], z[:, 96:106] * 0, z[:, 106:]], 1)
        z = self.body(z)
        d, c, h = self.curves(z).unbind(1)
        return self.cls(F.adaptive_avg_pool1d(z, 4).flatten(1)), d.sigmoid(), c, h


def loss(m, x, y):
    logits, d, c, h = m(x)
    t = y[:, 1, None]
    target = y[:, 3:41]
    axis = torch.arange(38, device=x.device) * 0.25 + 0.5
    soft = (-(axis - t).square() / 0.16).softmax(1)
    clock = -(soft * h.log_softmax(1)).sum(1)
    # Counterfactual target, unavailable to predictor at inference.
    clean = (
        F.smooth_l1_loss(c, y[:, 41:79], reduction="none", beta=0.1).mean(1) * y[:, 79]
    ).mean()
    deficit = (
        (d - target).abs() * (1 + 3 * torch.exp(-20 * (target - 0.1).abs()))
    ).mean()
    penalty = 0.0
    if m.training:
        logodds = logits[:, 0] - torch.logsumexp(logits[:, 1:], dim=1)
        pa, pb = logodds.chunk(2)
        left = y.chunk(2)[0]
        rank = F.softplus(1.0 - (pa - pb) * (2 * left[:, 0] - 1))
        penalty = (rank * left[:, 85]).mean()
    emphasis = 1 + 0.6 * (y[:, 1] >= 5).float()
    return (
        F.cross_entropy(logits, y[:, 2].long())
        + 3 * deficit
        + clean
        + 0.7 * (clock * y[:, 0] * emphasis).mean()
        + 0.8 * penalty
    )
