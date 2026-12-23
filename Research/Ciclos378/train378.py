"""Modelo temporal factorial. Tres desenlaces y distribución condicional de cruce."""

import time

import torch
from torch import nn
from torch.nn import functional as F


class Context(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.op = nn.Sequential(
            nn.GroupNorm(8, 64),
            nn.Conv1d(64, 128, 3, dilation=d, padding=d),
            nn.GLU(dim=1),
            nn.Dropout(0.12),
            nn.Conv1d(64, 64, 1),
        )

    def forward(self, x):
        return x + self.op(x)


class Model(nn.Module):
    def __init__(self, local):
        super().__init__()
        self.local = local
        self.register_buffer("center", torch.zeros(56))
        self.register_buffer("scale", torch.ones(56))
        self.register_buffer("bins", torch.arange(38) * 0.25 + 0.5)
        self.features = nn.Sequential(nn.Linear(56, 64), nn.SiLU(), nn.Linear(64, 64))
        self.stack = nn.Sequential(*(Context(d) for d in (1, 2, 4, 8, 1)))
        self.attention = nn.Linear(64, 2)
        self.context = nn.Sequential(
            nn.Linear(64 * 4, 96),
            nn.SiLU(),
            nn.Dropout(0.18),
            nn.Linear(96, 48),
            nn.SiLU(),
        )
        self.global_head = nn.Linear(48, 41)
        self.signal = nn.Sequential(nn.Linear(64 + 48, 32), nn.SiLU(), nn.Linear(32, 2))

    def forward(self, x):
        z = ((x - self.center) / self.scale).clamp(-5, 5)
        if not self.local:
            z = torch.cat([z[:, :, :36], torch.zeros_like(z[:, :, 36:])], 2)
        h = self.stack(self.features(z).transpose(1, 2)).transpose(1, 2)
        a = self.attention(h).softmax(1).transpose(1, 2) @ h
        c = self.context(torch.cat([a.flatten(1), h.mean(1), h[:, -4:].mean(1)], 1))
        g = self.global_head(c)
        s = self.signal(torch.cat([h, c[:, None, :].expand(-1, 38, -1)], 2))
        return g[:, :3], g[:, 3:] + s[:, :, 0], s[:, :, 1].sigmoid()


def objective(net, x, y, hard=False):
    t, stop, issue = y[:, :3].unbind(1)
    d = y[:, 3:]
    cls, logits, p = net(x)
    hit = (t > 0).float()
    group = (stop + 2 * hit).long()
    ce = F.cross_entropy(cls, group, reduction="none")
    density = (-0.5 * ((t[:, None] - net.bins) / 0.25) ** 2).softmax(1)
    timing = -(density * logits.log_softmax(1)).sum(1)
    cdf = logits.softmax(1).cumsum(1)
    # Pérdida de probabilidad acumulada. Conservar explícitamente el lado de 8 s.
    crps = ((cdf - (net.bins >= t[:, None]).float()) ** 2).sum(1) * 0.25
    border = (cdf[:, 29] - (t < 8).float()).square()
    residual = F.smooth_l1_loss(p, d, beta=0.025, reduction="none")
    tail = (p[:, 30] - p[:, -2:].mean(1)) - (d[:, 30] - d[:, -2:].mean(1))
    curve = 5 * residual.mean(1) + 14 * residual[:, 25:].mean(1) + 6 * tail.abs()
    weight = 1 + 0.9 * issue if hard else torch.ones_like(issue)
    cost = 1.4 * ce + (hit + stop) * curve + hit * (timing + 1.2 * crps + 0.6 * border)
    return (weight * cost).sum() / weight.sum()


def train(index, data, device, steps, batch, limit):
    torch.manual_seed(37801 + index % 4)
    local = bool((index // 4) % 2)
    hard = index >= 8
    model = Model(local).to(device)
    x, y = data["entrena"]
    model.center.copy_(x.mean((0, 1)))
    model.scale.copy_(x.std((0, 1)).clamp_min(0.005))
    opt = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.025)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.001, total_steps=steps, pct_start=0.10
    )
    trace = []
    begin = time.monotonic()
    best = float("inf")
    state = None
    for i in range(1, steps + 1):
        model.train()
        ids = torch.randint(len(x), (batch,), device=device)
        opt.zero_grad(set_to_none=True)
        loss = objective(model, x[ids], y[ids], hard)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        schedule.step()
        if i % 100 == 0 or i == steps:
            model.eval()
            with torch.no_grad():
                vx, vy = data["verifica"]
                dev = sum(
                    len(a) * objective(model, a, b).item()
                    for a, b in zip(vx.split(150), vy.split(150))
                ) / len(vx)
            trace.append([i, loss.item(), dev])
            if dev < best:
                best = dev
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
                }
            if time.monotonic() - begin > limit:
                break
    assert state is not None
    return state, {
        "index": index,
        "batch": batch,
        "steps": i,
        "local": local,
        "hard": hard,
        "minimum": best,
        "trace": trace,
    }
