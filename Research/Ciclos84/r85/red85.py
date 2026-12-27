"""Separar detención, activo todavía sin cruce, nulo y artefacto óptico."""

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
        self.project = nn.Sequential(nn.Linear(37, 48), nn.LayerNorm(48), nn.SiLU())
        self.filters = (
            nn.ModuleList(
                [nn.Conv1d(48, 48, 5, padding=2 * j, dilation=j) for j in (1, 2, 4)]
            )
            if self.family % 2
            else None
        )
        self.gru = nn.GRU(48, 32, bidirectional=True, batch_first=True)
        self.head = nn.Sequential(nn.Linear(64, 32), nn.SiLU(), nn.Linear(32, 2))
        self.cls = nn.Sequential(
            nn.Linear(192, 64), nn.SiLU(), nn.Dropout(0.14), nn.Linear(64, 5)
        )

    def forward(self, x):
        h = self.project(x)
        if self.filters is not None:
            for layer in self.filters:
                h = h + 0.45 * F.silu(layer(h.transpose(1, 2)).transpose(1, 2))
        h = self.gru(h)[0]
        z = self.head(h)
        p = z[..., 0].softmax(1)
        a = torch.cat([h.mean(1), (p.unsqueeze(-1) * h).sum(1), h[:, -4:].mean(1)], 1)
        return p, self.grid + 0.125 * z[..., 1].tanh(), self.cls(a)


def loss(m, x, y):
    target, t, kind = y.unbind(1)
    if m.training:
        # Una máscara por perfil para impedir que un canal determine toda la decisión.
        x = x * (torch.rand(len(x), 1, x.shape[-1], device=x.device) > 0.055)
    p, date, logits = m(x)
    dist = (-0.5 * ((m.grid - t[:, None]) / 0.27) ** 2).softmax(1)
    shape = (p.cumsum(1) - dist.cumsum(1)).square().mean(1)
    temporal = (
        -(dist * p.clamp_min(1e-7).log()).sum(1)
        + 4 * shape
        + 0.22 * (p * (date - t[:, None]).abs()).sum(1)
    )
    margin = logits[:, 0] - torch.logsumexp(logits[:, 1:], 1)
    loss = F.binary_cross_entropy_with_logits(margin, target, reduction="none")
    if m.family >= 2:
        loss = 0.30 * loss + 0.70 * F.cross_entropy(
            logits, kind.long(), reduction="none"
        )
    return (loss * (1 + 0.40 * (kind == 4)) + 0.44 * target * temporal).mean()
