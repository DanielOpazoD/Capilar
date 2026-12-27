"""Distribución del instante más una categoría explícita de no cruce en la ventana."""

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
        self.project = nn.Sequential(
            nn.Linear(61, 64), nn.LayerNorm(64), nn.SiLU(), nn.Dropout(0.085)
        )
        self.encoder = nn.GRU(64, 48, batch_first=True, bidirectional=True)
        self.local = nn.Sequential(nn.Linear(96, 48), nn.SiLU(), nn.Linear(48, 4))
        self.endpoint = nn.Sequential(nn.Linear(192, 32), nn.SiLU(), nn.Linear(32, 5))

    def forward(self, x):
        zones = x[..., 37:].reshape(len(x), 38, 13, 6)
        mean = zones.mean(2)
        center = zones[:, :, :5].mean(2)
        deviation = (zones - mean[:, :, None]).abs().mean(2)
        speed = mean - torch.cat([mean[:, :1], mean[:, :-1]], 1)
        z = self.project(
            torch.cat([x[..., :37], mean, center - mean, deviation, speed], -1)
        )
        h = self.encoder(z)[0]
        raw = self.local(h)
        judge = self.endpoint(torch.cat([h.mean(1), h[:, -3:].mean(1)], -1))
        if self.family % 2:
            # Riesgo discreto de cruce condicional a seguir bajo 90 %.
            hazard = raw[..., 0] - 3.3
            log_survival = F.logsigmoid(-hazard).cumsum(1)
            increments = F.logsigmoid(hazard) + torch.cat(
                [hazard[:, :1] * 0, log_survival[:, :-1]], 1
            )
            log_p = torch.cat([increments, log_survival[:, -1:]], 1)
        else:
            scores = torch.cat([raw[..., 0], judge[:, :1] + 3.3], 1)
            log_p = scores.log_softmax(1)
        return (
            log_p,
            self.grid + 0.125 * raw[..., 1].tanh(),
            judge,
            raw[..., 2],
            raw[..., 3],
        )


def loss(m, x, y):
    event, t, kind = y[:, :3].unbind(1)
    logp, dates, z, passed, rate = m(x)
    soft = (-0.5 * ((m.grid - t[:, None]) / 0.245) ** 2).softmax(1) * event[:, None]
    target = torch.cat([soft, 1 - event[:, None]], 1)
    ce = -(target * logp).sum(1)
    cdf = soft.cumsum(1)
    brier = (logp[:, :38].exp().cumsum(1) - cdf).square().mean(1)
    phase = F.binary_cross_entropy_with_logits(passed, cdf, reduction="none").mean(1)
    penalty = F.cross_entropy(z, kind.long(), reduction="none")
    e = (logp[:, :38].softmax(1) * (dates - t[:, None]).abs()).sum(1) * event
    d = y[:, 3:]
    delta = (d[:, :-1] - d[:, 1:]) * 12
    slope = F.smooth_l1_loss(rate[:, 1:], delta, reduction="none").mean(1) * (
        d[:, 0] > -8
    )
    weight = 1 + (0.7 * (t >= 6) if m.family >= 2 else 0)
    return (
        weight * (ce + 2 * brier + 0.4 * phase + 0.35 * e)
        + 0.38 * penalty
        + 0.65 * slope
    ).mean()
