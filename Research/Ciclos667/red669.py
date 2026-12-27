"""Distribución retrospectiva de primer cruce a partir de mapas individuales."""

import torch
from torch import nn
from torch.nn import functional as F
from observacion576 import C, R


def maps(z, q, pos):
    if (
        z.shape[1:] != (121, 21, 3)
        or q.shape != z.shape[:3]
        or pos.shape != (len(z), 121, 2)
    ):
        raise ValueError("Forma de la observación incompatible")
    z = z - z[:, :20].mean(1, keepdim=True)
    q = q - q[:, :20].mean(1, keepdim=True)
    valid = torch.isfinite(pos).all(2, keepdim=True)
    pos = torch.where(valid, pos, 0.0)
    pos = pos - pos[:, :20].mean(1, keepdim=True)
    xy = torch.tensor(C @ R.T / 4 + 1 / 8, dtype=z.dtype, device=z.device)
    core = z[:, :, :13] - xy @ z[:, :, 13:]
    axis = core[:, 20:23].mean(1, keepdim=True)
    norm = axis.square().sum(-1, keepdim=True)
    ratio = (core * axis).sum(-1, keepdim=True) / (norm + 0.0004)
    orth = (core - axis * ratio).mean(2)
    noise = core[:, :20].square().mean((1, 2), keepdim=True).add(0.0001).sqrt()
    snr = (core.mean(2) / noise.squeeze(2)).clamp(-8, 8)
    return (
        torch.cat(
            [
                z.flatten(2),
                q * 3,
                pos * 4,
                valid.float(),
                core.flatten(2),
                ratio.squeeze(-1),
                orth * 8,
                snr,
            ],
            2,
        )
        .clamp(-12, 12)
        .contiguous()
    )


class Residual(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.block = nn.Sequential(
            nn.GroupNorm(8, 80),
            nn.Conv1d(80, 80, 3, padding=d, dilation=d),
            nn.SiLU(),
            nn.Conv1d(80, 80, 1),
        )

    def forward(self, x):
        return x + self.block(x)


class Clock(nn.Module):
    def __init__(self, physical):
        super().__init__()
        self.physical = physical
        self.project = nn.Linear(145, 80)
        self.time = nn.Sequential(
            *(Residual(d) for d in (1, 2, 4, 8, 16, 32)), nn.GroupNorm(8, 80)
        )
        if physical:
            self.sources = nn.Sequential(nn.Linear(80, 48), nn.SiLU(), nn.Linear(48, 4))
        self.score = nn.Sequential(
            nn.Linear(84 if physical else 80, 48), nn.SiLU(), nn.Linear(48, 1)
        )
        self.tail = nn.Sequential(nn.Linear(240, 80), nn.SiLU(), nn.Linear(80, 2))

    def forward(self, x):
        h = self.time(self.project(x).transpose(1, 2)).transpose(1, 2)[:, 20:]
        s = None
        if self.physical:
            s = self.sources(h).float()
            s = torch.cat([s[:, :, :3], s[:, :, 3:].sigmoid()], 2)
        v = h if s is None else torch.cat([h, s], 2)
        # 100 intervalos de 100 ms, cruce posterior a 10 s, ausencia de cruce.
        score = self.score(v[:, 1:]).squeeze(2).float()
        tail = self.tail(
            torch.cat([h[:, :4].mean(1), h.mean(1), h[:, -5:].mean(1)], 1)
        ).float()
        return torch.cat([score, tail], 1), s


def objective(out, event, labels, grid):
    logits, s = out
    finite = torch.isfinite(event)
    t = event.clamp_max(11)
    density = (-0.5 * ((grid - t[:, None]) / 0.09) ** 2).softmax(1)
    target = torch.cat(
        [
            density * (t <= 10)[:, None],
            ((t > 10) & finite)[:, None],
            (~finite)[:, None],
        ],
        1,
    )
    logp = logits.log_softmax(1)
    cdf = logp.exp()[:, :100].cumsum(1)
    crps = (cdf - target[:, :100].cumsum(1)).square().mean()
    # Si el simulador solo aporta una cota, se suma la masa compatible.
    censored = (t > 10) & finite
    nll = torch.where(censored, -logp[:, 100:].logsumexp(1), -(target * logp).sum(1))
    loss = nll.mean() + 8 * crps
    if s is not None:

        def dist(a, b):
            return F.smooth_l1_loss(a, b, beta=0.025)

        loss = (
            loss
            + 7 * dist(s[:, :, :3], labels[:, :, :3])
            + 6 * dist(s[:, :, 3], labels[:, :, 3])
        )
        loss = loss + 2 * dist(s[:, :, :3].sum(2), labels[:, :, :3].sum(2))
        # Las dos observaciones coexisten solo durante la optimización.
        pairs = s.view(-1, 2, 4, 101, 4)
        loss = loss + 2 * dist(pairs[:, 0, :, :, [0, 3]], pairs[:, 1, :, :, [0, 3]])
    return loss
