"""Mezcla espacial de dos modelos locales de color y reloj con escala de error."""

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

        def branch(n):
            return nn.Sequential(
                nn.Conv1d(n, 80, 1),
                nn.SiLU(),
                nn.Conv1d(80, 64, 1),
                nn.SiLU(),
                nn.Conv1d(64, 39, 1),
            )

        self.log = branch(13 * 3 + 31 + 6)
        self.additive = branch(13 * 3 + 31 + 39 + 6)
        self.gate = nn.Sequential(
            nn.Conv1d(141, 48, 1), nn.SiLU(), nn.Conv1d(48, 13, 1), nn.Sigmoid()
        )
        self.prior = nn.Conv1d(37, w, 1)
        self.scale = nn.Sequential(
            nn.Linear(w * 4, 32), nn.SiLU(), nn.Linear(32, 1), nn.Softplus()
        )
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
        patches = obs[:, :65].reshape(len(x), 13, 5, 38)
        context = torch.cat([obs[:, 65:96], obs[:, 172:]], 1)
        a = self.log(torch.cat([patches[:, :, [0, 1, 4]].flatten(1, 2), context], 1))
        b = self.additive(
            torch.cat([patches[:, :, 2:].flatten(1, 2), context, obs[:, 133:172]], 1)
        )
        gate = self.gate(torch.cat([obs[:, :96], obs[:, 133:]], 1)).repeat_interleave(
            3, dim=1
        )
        if self.family == 0:
            gate = gate * 0 + 1
        if self.family == 1:
            gate = gate * 0
        color = gate * a + (1 - gate) * b
        direct = color.detach() if self.family == 2 else color
        hidden = self.body(torch.cat([direct, self.prior(obs[:, 96:133])], 1))
        dep, h = self.curve(hidden).unbind(1)
        return (
            self.classifier(F.adaptive_avg_pool1d(hidden, 4).flatten(1)),
            dep.sigmoid(),
            color.transpose(1, 2),
            h,
            self.scale(F.adaptive_avg_pool1d(hidden, 4).flatten(1)).flatten() + 0.04,
        )


def loss(m, x, y):
    cls, d, c, h, scale = m(x)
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
    mu = (h.softmax(1) * axis).sum(1)
    expected = (mu.detach() - y[:, 1]).abs()
    err = (expected / scale + scale.log()) * y[:, 0]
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
        + 0.68 * (clock * y[:, 0]).mean()
        + 0.24 * err.mean()
        + aux
    )
