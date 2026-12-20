"""Supervisión contrafactual. El compañero de entrenamiento nunca se entrega a la red."""

import torch
from torch import nn
from torch.nn import functional as F


def draw(x, y, n):
    assert n % 4 == 0
    # Un cuarto del lote son compañeros de anclas del grupo emparejable.
    i = torch.randint(len(x), (n // 2,), device=x.device)
    a = torch.randint(len(x) - 806, len(x), (n // 4,), device=x.device)
    idx = torch.cat([i, a, y[a, -1].long()])
    return x[idx], y[idx]


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        self.register_buffer("grid", 0.5 + 0.25 * torch.arange(38))
        self.optics = nn.Sequential(nn.Linear(6, 24), nn.SiLU(), nn.Linear(24, 16))
        self.input = nn.Sequential(
            nn.Linear(69, 64), nn.LayerNorm(64), nn.SiLU(), nn.Dropout(0.08)
        )
        self.gru = nn.GRU(64, 48, bidirectional=True, batch_first=True)
        self.head = nn.Sequential(nn.Linear(96, 40), nn.SiLU(), nn.Linear(40, 4))
        self.cls = nn.Sequential(
            nn.Linear(192, 48), nn.SiLU(), nn.Dropout(0.10), nn.Linear(48, 5)
        )

    def forward(self, x):
        h = self.optics(x[:, :, 37:].reshape(len(x), 38, 13, 6))
        z = self.input(
            torch.cat(
                [x[:, :, :37], h.mean(2), h[:, :, :5].mean(2) - h[:, :, 5:].mean(2)], 2
            )
        )
        state = self.gru(z)[0]
        raw = self.head(state)
        p = raw[..., 0].softmax(1)
        date = self.grid + 0.125 * raw[..., 1].tanh()
        evidence = self.cls(
            torch.cat([(p[:, :, None] * state).sum(1), state.mean(1)], 1)
        )
        return p, date, evidence, raw[..., 2], 0.01 + 0.06 * F.softplus(raw[..., 3])


def loss(m, x, y):
    a, t, kind = y[:, :3].unbind(1)
    d = y[:, 3:41]
    p, date, z, hat, s = m(x)
    target = (-0.5 * ((m.grid - t[:, None]) / 0.25) ** 2).softmax(1)
    crps = (p.cumsum(1) - target.cumsum(1)).square().sum(1) * 0.25
    time = (p * date).sum(1)
    reg = F.smooth_l1_loss(time, t, beta=0.20, reduction="none")
    clock = -(target * p.clamp_min(1e-7).log()).sum(1) + crps + 0.40 * reg
    margin = z[:, 0] - torch.logsumexp(z[:, 1:], 1)
    aux = F.binary_cross_entropy_with_logits(margin, a, reduction="none")
    cls = F.cross_entropy(z, kind.long(), reduction="none")
    curve = (
        ((hat - d).abs() / s + s.log()) * (1 + 0.6 * ((d - 0.10).abs() < 0.06))
    ).mean(1) * (d[:, 0] > -8)
    total = (
        0.40 * cls + 0.60 * aux + 0.19 * curve + 0.55 * clock * a * (1 + 0.5 * (t > 6))
    ).mean()
    if m.training:
        n = len(x) // 4

        def diff(v):
            return v[-2 * n : -n] - v[-n:]

        # Preservar el desfase entre retiradas estimadas al penalizar el cambio de fecha.
        active = a[-n:]
        clock_diff = diff(time - t).abs() + 0.25 * diff(p.cumsum(1)).square().sum(1)
        alarm = diff(margin.sigmoid()).abs()
        consistency = (active * clock_diff + 0.8 * alarm).mean()
        total = total + [0.0, 0.15, 0.50, 1.20][m.family] * consistency
    return total
