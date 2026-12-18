"""Tres especialistas de tiempo y un generalista. El permiso de emisión es independiente."""

import torch
from red73 import FAMILIES, VIEWS, K, dense
from red74 import Net as Previous
from red74 import loss as common
from torch import nn
from torch.nn import functional as F

__all__ = ["K", "FAMILIES", "VIEWS", "Net", "loss"]
LIMITS = ((0.50, 4.75), (2.50, 7.75), (5.00, 9.75))


class Net(Previous):
    def __init__(self, index):
        super().__init__(index)
        self.trace = nn.Linear(64, 35)
        self.timers = nn.Sequential(dense(32, 32), nn.Linear(32, 3))
        self.router = nn.Sequential(
            dense(32 * 5 + 12, 96), dense(96, 64), nn.Linear(64, 13)
        )
        self.register_buffer(
            "outside",
            torch.stack([(self.grid < a) | (self.grid > b) for a, b in LIMITS], 1),
        )

    def forward(self, x):
        y, track, local, score = super().forward(x)
        traj = torch.cat([track[..., :3], track[..., 35:]], -1)
        h = track[..., 3:35]
        logits = self.timers(h).masked_fill(self.outside, -1e4)
        prob = logits.softmax(1)
        g = self.grid.view(1, -1, 1)
        mean = (prob * g).sum(1)
        spread = ((prob * (g - mean[:, None]).square()).sum(1) + 1e-5).sqrt()
        clocks = torch.cat([mean, 0.6 * y[:, 1:2] + 0.4 * y[:, 2:3]], 1)
        # El selector aprende qué reloj acierta. No puede reducir la pérdida de riesgo
        # moviendo el objetivo. El error condicional y la ausencia de cruce se distinguen.
        features = [
            h[:, a:b].mean(1)
            for a, b in ((0, 4), (4, 12), (12, 20), (20, 30), (30, 38))
        ]
        features += [
            clocks.detach() / 5 - 1,
            spread.detach(),
            y[:, [3, 4, 5, 6, 7]].detach(),
        ]
        route = self.router(torch.cat(features, 1))
        risk = F.softplus(route[:, :4])
        reliability = route[:, 4:8]
        weights = (
            route[:, 8:12] - risk.detach() + 0.35 * reliability.detach()
        ).softmax(1)
        mixed = (clocks * weights).sum(1, keepdim=True)
        # 0:9 original, 9:13 tiempos, 13:17 pesos, 17:21 riesgo, 21 mezcla,
        # 22:26 acierto condicional, 26 cruce auxiliar, 27 log-supervivencia al cierre.
        out = torch.cat(
            [
                y,
                clocks,
                weights,
                risk,
                mixed,
                reliability,
                route[:, 12:],
                traj[:, -1, 6:7],
            ],
            1,
        )
        return out, traj, local, score, logits


class Cached:
    def __init__(self, net, data):
        self.grid, self.view, self.data = net.grid, net.view, data

    def __call__(self, x):
        return self.data


def loss(net, x, label, truth):
    y, traj, local, score, logits = net(x)
    old = common(Cached(net, (y[:, :9], traj, local, score)), x, label, truth)
    valid, yes, time, _, _ = label.unbind(1)
    weight = valid * yes * torch.where(time < 6, 2.5, 1.0)

    def avg(z, w=weight):
        return (z * w).sum() / w.sum().clamp_min(1.0)

    def hub(a, b):
        return F.smooth_l1_loss(a, b, beta=0.18, reduction="none")

    def bce(a, b):
        return F.binary_cross_entropy_with_logits(a, b, reduction="none")

    # En cada intervalo hay ejemplos compartidos con el siguiente. Normalización
    # por especialista para que la abundancia de casos lentos no anule al rápido.
    support = torch.stack([(time >= a) & (time <= b) for a, b in LIMITS], 1)
    allowed = support * weight[:, None]
    g = net.grid.view(1, -1, 1)
    target = (
        (-0.5 * ((g - time[:, None, None]) / 0.23).square())
        .masked_fill(net.outside, -1e4)
        .softmax(1)
    )
    spatial = -(target * logits.log_softmax(1)).sum(1)
    clocks = y[:, 9:13]
    diff = clocks - time[:, None]
    specialized = hub(diff[:, :3], torch.zeros_like(diff[:, :3])) + 0.25 * spatial
    error = diff.detach().abs()
    hits = (error < 0.5).float()
    gate = y[:, 13:17]
    # El maestro solo interviene durante el aprendizaje. Premia el acierto estricto
    # y reparte la confianza entre varios tiempos plausibles.
    ideal = (-error / 0.27 + 0.55 * hits).softmax(1)
    rank = -(ideal * gate.clamp_min(1e-7).log()).sum(1)
    conditional = (hub(y[:, 17:21], error) + 0.42 * bce(y[:, 22:26], hits)).mean(1)
    return (
        old
        + 0.60 * ((specialized * allowed).sum(0) / allowed.sum(0).clamp_min(1.0)).mean()
        + 0.40 * avg(conditional)
        + 0.28 * avg(rank)
        + 0.88 * avg(hub(y[:, 21], time))
        + 0.35 * avg(bce(y[:, 26], yes), valid)
    )
