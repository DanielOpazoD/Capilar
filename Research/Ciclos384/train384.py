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
    def __init__(self, specialist):
        super().__init__()
        self.specialist = specialist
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
        self.alternate = nn.Linear(48, 41)
        self.gate = nn.Linear(48, 1)
        self.signal = nn.Sequential(nn.Linear(64 + 48, 32), nn.SiLU(), nn.Linear(32, 2))

    def forward(self, x):
        z = ((x - self.center) / self.scale).clamp(-5, 5)
        h = self.stack(self.features(z).transpose(1, 2)).transpose(1, 2)
        a = self.attention(h).softmax(1).transpose(1, 2) @ h
        c = self.context(torch.cat([a.flatten(1), h.mean(1), h[:, -4:].mean(1)], 1))
        g = self.global_head(c)
        route = self.gate(c)
        if self.specialist:
            g = torch.lerp(g, self.alternate(c), route.sigmoid())
        s = self.signal(torch.cat([h, c[:, None, :].expand(-1, 38, -1)], 2))
        return g[:, :3], g[:, 3:] + s[:, :, 0], s[:, :, 1].sigmoid(), route


def objective(net, x, y, paired=0, ranking=False):
    t, stop, double = y[:, :3].unbind(1)
    d = y[:, 3:41]
    cls, logits, p, route = net(x)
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
    family = F.binary_cross_entropy_with_logits(route[:, 0], double, reduction="none")
    weight = 1 + 0.50 * (t >= 6).float() + 0.35 * stop
    cost = (
        1.45 * ce + (hit + stop) * curve + hit * (timing + 1.6 * crps + 1.25 * border)
    )
    loss = (weight * cost).sum() / weight.sum()
    if paired:
        loss = loss + 0.35 * family.mean()
        if ranking:
            # Los primeros segmentos son recuperaciones y sus controles emparejados.
            margin = cls[:, 2] - cls[:, :2].logsumexp(1)
            diff = margin[:paired] - margin[paired : 2 * paired]
            loss = loss + 0.8 * F.softplus(1 - diff).mean()
    return loss


def train(index, data, device, steps, batch, limit):
    torch.manual_seed(38401 + index % 4)
    specialist = bool((index // 4) % 2)
    ranking = index >= 8
    model = Model(specialist).to(device)
    x, y = data["entrena"]
    model.center.copy_(x.mean((0, 1)))
    model.scale.copy_(x.std((0, 1)).clamp_min(0.005))
    anchors = torch.where((y[:, 0] > 0) & (y[:, -1] >= 0))[0]
    mates = y[anchors, -1].long()
    assert (
        len(anchors) > 0
        and (y[mates, 1] == 1).all()
        and (y[mates, -1] == anchors).all()
    )
    paired = batch // 4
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
        r = torch.randint(len(anchors), (paired,), device=device)
        ids = torch.cat(
            (
                anchors[r],
                mates[r],
                torch.randint(len(x), (batch - 2 * paired,), device=device),
            )
        )
        opt.zero_grad(set_to_none=True)
        loss = objective(model, x[ids], y[ids], paired, ranking)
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
        "specialist": specialist,
        "ranking": ranking,
        "minimum": best,
        "trace": trace,
    }
