"""Cada prefijo produce su propio voto de cruce y su fecha retrospectiva."""

import torch
from torch import nn
import torch.nn.functional as F


def draw(x, y, n):
    i = torch.randint(len(x), (n // 3,), device=x.device)
    take = torch.cat([i, y[i, 4].long(), y[i, 3].long()])
    return x[take], y[take]


class Left(nn.Module):
    def __init__(self, w, d):
        super().__init__()
        self.norm = nn.LayerNorm(w)
        self.left = 2 * d
        self.conv = nn.Conv1d(w, w, 3, dilation=d)
        self.out = nn.Sequential(nn.SiLU(), nn.Dropout(0.08), nn.Linear(w, w))

    def forward(self, x):
        v = self.norm(x).transpose(1, 2)
        return x + self.out(self.conv(F.pad(v, (self.left, 0))).transpose(1, 2))


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        self.front = nn.Sequential(
            nn.Linear(141, 96), nn.SiLU(), nn.Linear(96, 64), nn.SiLU()
        )
        self.diffuse = nn.Linear(64, 39)
        self.encoder = nn.Linear(103, 64)
        self.blocks = nn.Sequential(
            *[Left(64, j) for j in (1, 2, 4, 8, 16)], nn.LayerNorm(64)
        )
        self.project = nn.Linear(64, 5)

    def forward(self, x):
        # Excluir los 37 descriptores del lector retrospectivo.
        obs = torch.cat([x[:, :, :96], x[:, :, 133:]], 2)
        local = self.front(obs)
        color = self.diffuse(local)
        z = local if self.family % 2 else torch.zeros_like(local)
        v = self.encoder(torch.cat([color, z], 2))
        f = self.blocks(v)
        vote, dep, delay, unc, peak = self.project(f).unbind(2)
        axis = x.new_ones(x.shape[:2]).cumsum(1) * 0.25 + 0.25
        date = axis - F.softplus(delay) + 0.125
        return vote, dep.sigmoid(), color, date, F.softplus(unc), peak


def loss(m, x, y):
    vote, d, c, date, unc, h = m(x)
    t = y[:, 1:2]
    axis = torch.arange(38, device=x.device) * 0.25 + 0.5
    state = (axis >= t).float() * y[:, :1]
    target = y[:, 6:44]
    clean = y[:, 44:].reshape(len(y), 38, 39)
    near = torch.exp(-16 * (target - 0.1).abs())
    w = 1 + 2 * near
    error = (date - t).abs()
    term = F.binary_cross_entropy_with_logits(vote, state, reduction="none")
    if m.family >= 2:
        term = term * (1 + 1.5 * near)
    time = (
        F.smooth_l1_loss(date, t.expand_as(date), beta=0.25, reduction="none") * state
    ).sum(1) / state.sum(1).clamp(min=1)
    scale = ((unc - error.detach()).abs() * state).mean()
    soft = (-(axis - t).square() / 0.15).softmax(1)
    clock = (-(soft * h.log_softmax(1)).sum(1) * y[:, 0]).mean()
    aux = 0.0
    if m.training:
        a, b, e = vote.chunk(3)
        u, v, _ = state.chunk(3)
        rank = (F.softplus(0.8 - (a - b) * (u - v)) * (u - v).abs()).mean()
        aux = rank + 0.75 * (a.sigmoid() - e.sigmoid()).abs().mean()
    return (
        2 * term.mean()
        + term[:, -1].mean()
        + 3 * time.mean()
        + scale
        + 0.55 * clock
        + 4 * ((target - d).abs() * w).mean()
        + 3 * F.smooth_l1_loss(c, clean, beta=0.09)
        + aux
    )
