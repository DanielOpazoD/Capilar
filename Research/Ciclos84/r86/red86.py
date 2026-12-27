"""Reloj espacial. Los datos de cada parche se codifican con pesos compartidos."""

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
        self.register_buffer(
            "radius", torch.tensor([0.0] + [0.5] * 4 + [1.0] * 8).view(1, 1, 13, 1)
        )
        self.patch = nn.Sequential(
            nn.Linear(13, 24), nn.SiLU(), nn.Linear(24, 16), nn.SiLU()
        )
        self.attend = nn.Linear(16, 1)
        self.context = nn.Sequential(
            nn.Linear(37, 32), nn.LayerNorm(32), nn.SiLU(), nn.Dropout(0.10)
        )
        self.gru = nn.GRU(64, 48, bidirectional=True, batch_first=True)
        self.head = nn.Sequential(nn.Linear(96, 40), nn.SiLU(), nn.Linear(40, 4))
        self.cls = nn.Sequential(
            nn.Linear(192, 48), nn.SiLU(), nn.Dropout(0.16), nn.Linear(48, 5)
        )

    def forward(self, x):
        pts = x[..., 37:].reshape(len(x), 38, 13, 6)
        delta = pts - torch.cat((pts[:, :1], pts[:, :-1]), 1)
        local = self.patch(
            torch.cat([pts, delta, self.radius.expand(len(x), 38, 13, 1)], -1)
        )
        scores = self.attend(local)
        if self.training:
            scores = scores - 12 * (
                torch.rand(len(x), 1, 13, 1, device=x.device) < 0.14
            )
        w = scores.softmax(2)
        avg = (local * w).sum(2)
        spread = ((local - avg[:, :, None]).abs() * w).sum(2)
        common = x[:, :, :37]
        if self.family % 2:
            # Retirar las probabilidades de 83, preservar la óptica y el tiempo.
            common = torch.cat(
                [
                    common[:, :, :10] * 0,
                    common[:, :, 10:14],
                    common[:, :, 14:22] * 0,
                    common[:, :, 22:],
                ],
                2,
            )
        state = self.gru(torch.cat([avg, spread, self.context(common)], 2))[0]
        z = self.head(state)
        p = z[..., 0].softmax(1)
        logits = self.cls(
            torch.cat([(p[:, :, None] * state).sum(1), state[:, -6:].mean(1)], 1)
        )
        return (
            p,
            self.grid + 0.125 * z[..., 1].tanh(),
            logits,
            z[..., 2],
            0.01 + 0.05 * F.softplus(z[..., 3]),
        )


def loss(m, x, y):
    valid, t, kind = y[:, :3].unbind(1)
    d = y[:, 3:]
    p, date, logit, hat, s = m(x)
    soft = (-0.5 * ((m.grid - t[:, None]) / 0.28) ** 2).softmax(1)
    ordinal = (soft.cumsum(1) - p.cumsum(1)).square().sum(1) * 0.25
    clock = (
        -(soft * p.clamp_min(1e-7).log()).sum(1)
        + ordinal
        + 0.20 * (p * (date - t[:, None]).abs()).sum(1)
    )
    available = d[:, 0] > -8
    weight = 1 + 1.5 * ((d - 0.10).abs() < 0.09)
    residual = (((hat - d).abs() / s + s.log()) * weight).mean(1)
    direct = (
        F.binary_cross_entropy_with_logits(
            (0.10 - hat) / s, (d <= 0.10).float(), reduction="none"
        )
        * weight
    ).mean(1)
    evidence = F.cross_entropy(logit, kind.long(), reduction="none")
    return (
        evidence
        + 0.5 * clock * valid * (1 + 0.6 * (t > 6))
        + available * (0.22 * residual + (0.28 if m.family >= 2 else 0.0) * direct)
    ).mean()
