"""Invariancia por pares y evolución de gradientes en cuatro escalas."""

import torch
from torch import nn
import torch.nn.functional as F


def draw(x, y, n):
    half = n // 2
    i = torch.randint(len(x), (half,), device=x.device)
    # Attach observed nuisance residuals to both crossings and controls.
    weights = ((y[:, 81] == 1) & (y[:, 82] == 1)).float()
    j = torch.multinomial(weights, half, replacement=True)
    artifact = x[j] - x[y[j, 80].long()]
    perturbed = x[i] + artifact * torch.rand(half, 1, 1, device=x.device) * 0.95
    return torch.cat([x[i], perturbed]), torch.cat([y[i], y[i]])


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
            nn.BatchNorm1d(118),
            nn.Conv1d(118, w, 1),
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
        grad = z[:, 74:] - F.pad(z[:, 74:, : -1 - j], (1 + j, 0), mode="replicate")
        z = torch.cat([z, grad], 1)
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
    target_class = torch.where(y[:, 2] >= 4, 1, y[:, 2].long())
    penalty = 0.0
    if m.training:
        da, db = d.chunk(2)
        pa, pb = logits.softmax(1).chunk(2)
        penalty = 0.6 * (pa - pb).abs().sum(1).mean() + 2.0 * (da - db).abs().mean()
    return (
        F.cross_entropy(logits, target_class)
        + 3 * deficit
        + clean
        + 0.65 * (clock * y[:, 0]).mean()
        + penalty
    )
