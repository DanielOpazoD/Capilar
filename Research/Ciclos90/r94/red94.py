"""Incertidumbre temporal y estabilidad del tiempo ante cambios de óptica."""

import torch
from torch import nn
import torch.nn.functional as F


def draw(x, y, n):
    i = torch.randint(len(x), (n // 3,), device=x.device)
    k = torch.cat([i, y[i, 84].long(), y[i, 80].long()])
    return x[k], y[k]


class Block(nn.Module):
    def __init__(self, w, d):
        super().__init__()
        self.stack = nn.Sequential(
            nn.BatchNorm1d(w),
            nn.Conv1d(w, w, 3, padding=d, dilation=d),
            nn.SiLU(),
            nn.Dropout(0.12),
            nn.Conv1d(w, w, 1),
        )

    def forward(self, x):
        return x + self.stack(x)


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        w = 48
        self.body = nn.Sequential(
            nn.BatchNorm1d(133),
            nn.Conv1d(133, w, 1),
            *[Block(w, d) for d in [1, 2, 4, 8]],
            nn.BatchNorm1d(w),
            nn.SiLU(),
        )
        self.curves = nn.Conv1d(w, 3, 1)
        self.scale = nn.Sequential(
            nn.Linear(w * 4, 32), nn.SiLU(), nn.Linear(32, 1), nn.Softplus()
        )
        self.art = nn.Sequential(nn.Linear(w * 4, 32), nn.SiLU(), nn.Linear(32, 4))
        self.cls = nn.Sequential(
            nn.Linear(w * 4, 48), nn.SiLU(), nn.Dropout(0.2), nn.Linear(48, 6)
        )

    def forward(self, x):
        z = x.transpose(1, 2)
        j = self.family
        # Preserve local tracking and the observations of the older reader.
        if j == 1:
            z = torch.cat([z[:, :65] * 0, z[:, 65:]], 1)
        if j == 2:
            z = torch.cat([z[:, :96], z[:, 96:106] * 0, z[:, 106:]], 1)
        z = self.body(z)
        d, c, h = self.curves(z).unbind(1)
        return (
            self.cls(F.adaptive_avg_pool1d(z, 4).flatten(1)),
            d.sigmoid(),
            c,
            h,
            self.art(F.adaptive_avg_pool1d(z, 4).flatten(1)),
            self.scale(F.adaptive_avg_pool1d(z, 4).flatten(1)).flatten() + 0.04,
        )


def loss(m, x, y):
    logits, d, c, h, art, scale = m(x)
    t = y[:, 1, None]
    target = y[:, 3:41]
    axis = torch.arange(38, device=x.device) * 0.25 + 0.5
    soft = (-(axis - t).square() / 0.16).softmax(1)
    clock = -(soft * h.log_softmax(1)).sum(1)
    # Counterfactual target, unavailable to predictor at inference.
    clean = (
        F.smooth_l1_loss(c, y[:, 41:79], reduction="none", beta=0.1).mean(1) * y[:, 79]
    ).mean()
    deficit = (
        (d - target).abs() * (1 + 3 * torch.exp(-20 * (target - 0.1).abs()))
    ).mean()
    target_class = torch.where(y[:, 2] >= 4, 1, y[:, 2].long())
    state = F.cross_entropy(logits, target_class)
    optical = (
        F.cross_entropy(art, y[:, 81].long().clamp(max=3), reduction="none") * y[:, 83]
    ).mean()
    dist = h.softmax(1)
    mu = (dist * axis).sum(1)
    observed = (mu.detach() - y[:, 1]).abs()
    uncertainty = observed / scale + scale.log()
    crps = (dist.cumsum(1) - (axis >= t).float()).square().sum(1) * 0.25
    temporal = (
        (crps + 0.48 * clock + 0.23 * uncertainty)
        * y[:, 0]
        * (1 + 0.35 * (y[:, 1] > 5).float())
    )
    penalty = 0.0
    if m.training:
        logodds = logits[:, 0] - torch.logsumexp(logits[:, 1:], dim=1)
        pa, pb, pc = logodds.chunk(3)
        left = y.chunk(3)[0]
        da, db, dc = d.chunk(3)
        rank = F.softplus(1.0 - (pa - pb) * (2 * left[:, 0] - 1))
        intact = left[:, 82] * (left[:, 81] < 4)
        invariant = (da - dc).abs().mean(1) * 3 + (pa.sigmoid() - pc.sigmoid()).abs()
        ta, tb, tc = mu.chunk(3)
        delta_time = F.smooth_l1_loss(ta, tc, reduction="none", beta=0.25)
        invariant = invariant + delta_time * left[:, 0]
        penalty = (
            0.65 * (rank * left[:, 85]).mean()
            + (0.65 if m.family == 3 else 1.55) * (invariant * intact).mean()
        )
    return state + 3 * deficit + clean + 1.3 * temporal.mean() + penalty + 0.5 * optical
