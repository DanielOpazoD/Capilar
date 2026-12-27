"""Cambio de estado y pérdida de distribución para evitar adelantos del T90."""

import torch
from torch import nn
import torch.nn.functional as F


def draw(x, y, n):
    i = torch.randint(len(x), (n // 3,), device=x.device)
    ids = torch.cat([i, y[i, 4].long(), y[i, 3].long()])
    return x[ids], y[ids]


class Block(nn.Module):
    def __init__(self, w, d):
        super().__init__()
        self.layers = nn.Sequential(
            nn.BatchNorm1d(w),
            nn.Conv1d(w, w, 3, padding=d, dilation=d),
            nn.SiLU(),
            nn.Dropout(0.10),
            nn.Conv1d(w, w, 1),
        )

    def forward(self, z):
        return z + self.layers(z)


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        w = 48
        self.encoder = nn.Sequential(
            nn.Conv1d(141, 96, 1),
            nn.SiLU(),
            nn.Conv1d(96, 96, 1),
            nn.SiLU(),
            nn.Conv1d(96, w, 1),
            nn.SiLU(),
        )
        self.prior = nn.Conv1d(37, w, 1)
        self.refine = nn.Sequential(
            nn.Conv1d(w, w, 3, padding=1), nn.SiLU(), nn.Conv1d(w, w, 3, padding=1)
        )
        self.paint = nn.Conv1d(w, 39, 1)
        self.body = nn.Sequential(
            nn.BatchNorm1d(39 + w),
            nn.Conv1d(39 + w, w, 1),
            *[Block(w, j) for j in [1, 2, 4, 8]],
            nn.BatchNorm1d(w),
            nn.SiLU(),
        )
        self.curve = nn.Conv1d(w, 2, 1)
        self.classifier = nn.Sequential(
            nn.Linear(w * 4, 48), nn.SiLU(), nn.Dropout(0.18), nn.Linear(48, 4)
        )

    def forward(self, x):
        obs = x.transpose(1, 2)
        # Frame-local log ratios, linear contrasts, peripheral references and quality.
        local = torch.cat([obs[:, :96], obs[:, 133:]], 1)
        features = self.encoder(local)
        if self.family in (1, 3):
            features = features + self.refine(features)
        color = self.paint(features)
        direct = color
        clock = (
            self.prior(obs[:, 96:133])
            if self.family >= 2
            else torch.zeros_like(obs[:, :48])
        )
        hidden = self.body(torch.cat([direct, clock], 1))
        dep, h = self.curve(hidden).unbind(1)
        return (
            self.classifier(F.adaptive_avg_pool1d(hidden, 4).flatten(1)),
            dep.sigmoid(),
            color.transpose(1, 2),
            h,
        )


def loss(m, x, y):
    cls, d, c, h = m(x)
    target = y[:, 6:44]
    clean = y[:, 44:].reshape(len(y), 38, 39)
    # Preserve both early bleaching and the far smaller tail.
    wt = 1 + 2 * torch.exp(-16 * (target - 0.10).abs())
    color = F.smooth_l1_loss(c, clean, beta=0.10, reduction="none").mean(2)
    slope = F.smooth_l1_loss(
        c[:, 2:] - c[:, :-2], clean[:, 2:] - clean[:, :-2], beta=0.07
    )
    deficit = ((target - d).abs() * wt).mean()
    label = torch.where(y[:, 2] >= 4, 1, y[:, 2].long())
    axis = torch.arange(38, device=x.device) * 0.25 + 0.5
    soft = (-(axis - y[:, 1, None]).square() / 0.16).softmax(1)
    clock = -(soft * h.log_softmax(1)).sum(1)
    dist = h.softmax(1)
    cum = dist.cumsum(1)
    # The supervisor for a stop is "not yet" even when the current window looks pale.
    observed = (axis >= y[:, 1, None]).float() * y[:, 0, None]
    crossed = cum * cls.softmax(1)[:, :1]
    crps = (cum - observed).square().sum(1) * 0.25
    brier = (crossed - observed).square().mean()
    center = (dist * axis).sum(1)
    timing = F.smooth_l1_loss(center, y[:, 1], beta=0.30, reduction="none")
    aux = 0.0
    if m.training:
        logit = cls[:, 0] - torch.logsumexp(cls[:, 1:], 1)
        a, b, t = logit.chunk(3)
        u, v, w = y.chunk(3)
        rank = F.softplus(0.8 - (a - b) * (2 * u[:, 0] - 1)) * (u[:, 0] != v[:, 0])
        p, _, q = c.chunk(3)
        eq = (p - q).abs().mean((1, 2)) + (a.sigmoid() - t.sigmoid()).abs()
        aux = 0.65 * rank.mean() + 1.2 * eq.mean()
    return (
        3.5 * (color * wt).mean()
        + slope
        + 3 * deficit
        + F.cross_entropy(cls, label)
        + ((0.46 * clock + 0.75 * crps + 0.52 * timing) * y[:, 0]).mean()
        + 2.0 * brier
        + aux
    )
