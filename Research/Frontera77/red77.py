"""Retrospective T90. Inputs are sampled sensor values only."""

import torch
from torch import nn
from torch.nn import functional as F

FAMILIES = ("masa", "riesgo", "condicional")
VIEWS = tuple(f"{v}-{i}" for i in range(3) for v in ("falange", "anillo", "densidad"))
K = 13


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.view = index // 3 % 3
        self.kind = index % 3
        self.spatial = index // 9
        self.full = self.spatial != 0
        self.register_buffer("grid", 0.5 + 0.25 * torch.arange(38))
        self.embed = nn.Sequential(
            nn.Linear(25, 48), nn.LayerNorm(48), nn.SiLU(), nn.Linear(48, 32), nn.SiLU()
        )
        self.local = nn.Linear(32, 2)
        self.gru = nn.GRU(66, 48, batch_first=True, bidirectional=True)
        self.out = nn.Sequential(
            nn.Linear(96, 48), nn.SiLU(), nn.Dropout(0.12), nn.Linear(48, 3)
        )
        self.none = nn.Linear(96, 1)

    def forward(self, x):
        c, r, s, b, ref = x[..., :15].chunk(5, -1)
        u = (c - s, c - r, 150 * torch.log1p(((c - s) / (ref + 26)).clamp_min(-0.94)))[
            self.view
        ]
        init = u[:, :4].mean(1, keepdim=True)
        p = (u * init).sum(-1, keepdim=True) / (
            init.square().sum(-1, keepdim=True) + 20
        )
        a = torch.cat(
            [
                u / 12,
                (c - b) / 6,
                (r - s) / 9,
                init.expand_as(c) / 12,
                p,
                (u - p * init) / 6,
                (u - u[:, :, :5].mean(2, keepdim=True)) / 5,
                (u - torch.cat([u[:, :3], u[:, :-3]], 1)) / 6,
                x[..., 15:16],
                x[..., 18:20] / 14,
            ],
            -1,
        )
        h = self.embed(a.clamp(-6, 6))
        local = self.local(h)
        pooled = (h * local[..., 1:].softmax(2)).sum(2)
        z = torch.cat(
            [
                pooled,
                h.mean(2),
                p.mean(2),
                self.grid[None, :, None].expand(len(x), -1, -1) / 10,
            ],
            -1,
        )
        y = self.gru(z)[0]
        score, residual, passed = self.out(y).unbind(-1)
        none = self.none(y.mean(1))
        if self.kind == 0:
            logp = torch.cat([score, none], 1).log_softmax(1)
        elif self.kind == 1:
            risk = score - 3
            survival = F.pad(F.logsigmoid(-risk).cumsum(1), (1, 0))
            logp = survival + F.pad(F.logsigmoid(risk), (0, 1))
        else:
            logp = torch.cat(
                [score.log_softmax(1) + F.logsigmoid(-none), F.logsigmoid(none)], 1
            )
        return logp, residual, passed, local[..., 0]


def loss(net, x, label, truth, shift=None):
    valid, yes, t, _, _ = label.unbind(1)
    lp, res, passed, local = net(x)
    dt = net.grid - t[:, None]
    target = (-0.5 * (dt / 0.18).square()).softmax(1) * yes[:, None]
    nll = -(target * lp[:, :-1]).sum(1) - (1 - yes) * lp[:, -1]
    cdf = lp[:, :-1].exp().cumsum(1)
    reached = target.cumsum(1)
    ordinal = (cdf - reached).square().mean(1)
    # Neighboring negatives with the same hand, including stalled recovery.
    odds = torch.logsumexp(lp[:, :-1], 1) - lp[:, -1]
    gap = odds.reshape(-1, 6)[:, :4].reshape(-1, 2)
    pairs = valid.reshape(-1, 6)[:, :4].reshape(-1, 2).prod(1)
    rank = (
        F.softplus(0.6 - gap[:, 0] + gap[:, 1]) * pairs
    ).sum() / pairs.sum().clamp_min(1)
    loss = nll + 3 * ordinal
    if net.full:
        aux = (res * 0.25 - truth[..., 13]).abs() / (0.09 + truth[..., 13].abs())
        spatial = (local * 0.28 - truth[..., :13]).abs() / (0.1 + truth[..., :13].abs())
        loss = (
            loss
            + 0.55 * aux.mean(1)
            + 0.32 * spatial.mean((1, 2))
            + 0.45
            * F.binary_cross_entropy_with_logits(
                passed, reached, reduction="none"
            ).mean(1)
        )
    if net.spatial == 2:
        loss = loss + 0.55 * yes * (1 - (lp[:, :-1].exp() * (dt.abs() < 0.5)).sum(1))
    w = valid * (1 + 0.5 * yes * (t >= 7))
    return (w * loss).sum() / w.sum().clamp_min(1) + (
        0.25 * rank if net.spatial == 2 else 0
    )
