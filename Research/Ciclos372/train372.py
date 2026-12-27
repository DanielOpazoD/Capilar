"""Dos lectores temporales con igual presupuesto de parámetros, uno observa sensibilidad a la luz."""

import time
import torch
from torch import nn
from torch.nn import functional as F


class Block(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.op = nn.Sequential(
            nn.Conv1d(48, 48, 3, dilation=d, padding=d),
            nn.GroupNorm(6, 48),
            nn.SiLU(),
            nn.Dropout(0.12),
            nn.Conv1d(48, 48, 1),
        )

    def forward(self, x):
        return x + self.op(x)


class Joint(nn.Module):
    def __init__(self, multi):
        super().__init__()
        self.multi = multi
        self.register_buffer("center", torch.zeros(36))
        self.register_buffer("spread", torch.ones(36))
        self.register_buffer("bins", torch.arange(38) * 0.25 + 0.5)
        self.enc = nn.Sequential(
            nn.Linear(36, 32), nn.SiLU(), nn.Linear(32, 32), nn.SiLU()
        )
        self.project = nn.Linear(96, 48)
        self.blocks = nn.Sequential(*(Block(k) for k in (1, 2, 4, 8)))
        self.pool = nn.Sequential(
            nn.Linear(48 * 4, 80), nn.SiLU(), nn.Dropout(0.2), nn.Linear(80, 40)
        )
        self.trace = nn.Sequential(nn.Linear(48, 24), nn.SiLU(), nn.Linear(24, 1))

    def forward(self, x):
        z = self.enc(((x - self.center) / self.spread).clamp(-5, 5))
        a, b, c = z.unbind(1)
        if not self.multi:
            b, c = a, a
        # Las pendientes y curvaturas se calculan para la misma corrección en cada instante.
        h = self.project(torch.cat((a, c - b, c + b - 2 * a), -1))
        h = self.blocks(h.transpose(1, 2)).transpose(1, 2)
        d = self.trace(h).squeeze(-1).sigmoid()
        s = self.pool(
            torch.cat(
                (h.mean(1), h[:, 24:].mean(1), h[:, 29:32].mean(1), h[:, -3:].mean(1)),
                1,
            )
        )
        return d, s[:, 0], s[:, 1], s[:, 2:]


def objective(model, x, y):
    d, event, late, logits = model(x)
    t, stop = y[:, :2].unbind(1)
    expected = y[:, 2:]
    ok = (t > 0).float()
    active = ok + stop
    e = F.smooth_l1_loss(d, expected, beta=0.025, reduction="none")
    dt = (d[:, 30] - d[:, -2:].mean(1)) - (expected[:, 30] - expected[:, -2:].mean(1))
    curve = (
        6 * e.mean(1)
        + 16 * e[:, 25:].mean(1)
        + 8 * F.smooth_l1_loss(dt, torch.zeros_like(dt), beta=0.02, reduction="none")
    )
    target = (-0.5 * ((model.bins - t[:, None]) / 0.28).square()).softmax(1)
    timing = -(target * logits.log_softmax(1)).sum(1)
    pred = logits.softmax(1) @ model.bins
    timing = timing + 0.55 * F.smooth_l1_loss(pred, t, beta=0.35, reduction="none")
    classification = F.binary_cross_entropy_with_logits(event, ok, reduction="none")
    boundary = F.binary_cross_entropy_with_logits(
        late, (t >= 8).float(), reduction="none"
    )
    return (
        active * curve
        + (1 + 0.4 * stop) * classification
        + ok * (timing + 0.45 * boundary)
    ).mean()


def train(index, data, device, steps, batch, limit):
    torch.manual_seed(37200 + index % 4)
    model = Joint(index >= 4).to(device)
    x, y = data["entrena"]
    model.center.copy_(x.mean((0, 1, 2)))
    model.spread.copy_(x.std((0, 1, 2)).clamp_min(0.005))
    opt = torch.optim.AdamW(model.parameters(), lr=0.0016, weight_decay=0.02)
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.0016, total_steps=steps, pct_start=0.12
    )
    begin = time.monotonic()
    best = float("inf")
    state = None
    trace = []
    for i in range(1, steps + 1):
        model.train()
        ix = torch.randint(len(x), (batch,), device=device)
        opt.zero_grad(set_to_none=True)
        loss = objective(model, x[ix], y[ix])
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 2)
        opt.step()
        sched.step()
        if i % 100 == 0 or i == steps:
            model.eval()
            with torch.no_grad():
                vx, vy = data["verifica"]
                dev = sum(
                    len(xx) * objective(model, xx, yy).item()
                    for xx, yy in zip(vx.split(256), vy.split(256))
                ) / len(vx)
            trace.append([i, loss.item(), dev])
            if dev < best:
                best = dev
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
                }
            if time.monotonic() - begin >= limit:
                break
    assert state is not None
    return state, dict(
        index=index, batch=batch, steps=i, trace=trace, minimum=best, multi=model.multi
    )
