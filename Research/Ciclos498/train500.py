"""Clasificar evento, lado y contradicciones. Reconstrucción temporal como tarea auxiliar."""

import time
import torch
from torch import nn
from torch.nn import functional as F


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.register_buffer("center", torch.zeros(420))
        self.register_buffer("scale", torch.ones(420))
        self.register_buffer("bins", torch.arange(76) / 8 + 0.5625)
        self.inp = nn.Conv1d([48, 172, 420, 420][arm], 64, 1)
        self.blocks = nn.ModuleList(
            nn.Sequential(
                nn.Conv1d(64, 64, 3, padding=d, dilation=d),
                nn.SiLU(),
                nn.Dropout1d(0.16),
                nn.Conv1d(64, 64, 1),
            )
            for d in (1, 2, 4, 1)
        )
        self.read = nn.Sequential(
            nn.Linear(64 * 5, 96), nn.SiLU(), nn.Dropout(0.25), nn.Linear(96, 80)
        )
        self.curve = nn.Conv1d(64, 1, 1)

    def forward(self, x):
        z = ((x - self.center) / self.scale).clamp(-5, 5)
        h = F.silu(self.inp(z[:, :, (372, 248, 0, 0)[self.arm] :].transpose(1, 2)))
        for block in self.blocks:
            h = h + block(h)
        a = h[:, :, 12:15].mean(2)
        b = h[:, :, 16:].mean(2)
        out = self.read(torch.cat((h.mean(2), a, h[:, :, 15], b, b - a), 1))
        return out[:, :4], out[:, 4:], self.curve(h).squeeze(1)


def initial(x):
    # Los dos relojes anteriores a la fecha y la estimación de cruce de 494.
    return (x[:, 0, 376] + x[:, 0, 380] + x[:, 0, 384]) / 3, (
        x[:, 0, 378] + x[:, 0, 382] + x[:, 0, 385]
    ) / 3


def objective(model, x, y, paired=False):
    v, t, d = model(x)
    actual = y[:, 0]
    arrived = (actual > 0).float()
    late = (actual >= 8).float()
    evt, side = initial(x)
    against = (late != (side >= 0.5)).float()
    error = (arrived != (evt >= 0.5)).float()
    bce = F.binary_cross_entropy_with_logits
    aux = bce(v[:, 0], arrived) + 0.55 * bce(v[:, 2], error)
    loss = bce(v[:, 1], late, reduction="none") + 0.65 * bce(
        v[:, 3], against, reduction="none"
    )
    p = t.softmax(1)
    binid = ((actual - 0.5) * 8).floor().long().clamp(0, 75)
    loss += 0.17 * F.cross_entropy(t, binid, reduction="none")
    loss += 0.5 * F.smooth_l1_loss(p @ model.bins, actual, beta=0.25, reduction="none")
    # Déficit en torno a 10 % expresado en unidades de 5 puntos porcentuales.
    target = ((0.90 - y[:, 4::2]) * 20).clamp(-3, 5)
    aux += 0.22 * F.smooth_l1_loss(d, target, beta=0.3)
    if paired:
        n = len(y) // 2
        # No penalizar por igualar secuencias con observaciones idénticas.
        ok = (x[:n, -4:, :372] - x[n:, -4:, :372]).abs().mean((1, 2)) > 1e-4
        aux += 0.35 * (ok * F.relu(1 - v[:n, 0] + v[n:, 0])).mean()
    return aux + (arrived * loss).sum() / arrived.sum().clamp_min(1)


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    torch.manual_seed(50000 + index)
    x, y = data["entrena"]
    vx, vy = data["verifica"]
    keep = (y[:, 2] > 0) & (y[:, 3] != fold)
    model = Model(arm).to(device)
    model.center.copy_(x[keep].mean((0, 1)))
    model.scale.copy_(x[keep].std((0, 1)).clamp_min(0.005))
    ids = torch.arange(len(x), device=device)
    active = ids[keep & (y[:, 0] > 0)]
    assert torch.all(y[active + 3, 1] == 1)
    weights = torch.ones_like(y[active, 0])
    if arm == 3:
        weights += 2 * ((y[active, 0] - 8).abs() <= 0.5)
    sel = active[torch.multinomial(weights, batch * steps // 2, replacement=True)].view(
        steps, -1
    )
    choices = torch.cat(
        (sel, sel + 3 + 3 * (torch.rand_like(sel.float()) < 0.25).long()), 1
    )
    opt = torch.optim.AdamW(model.parameters(), lr=0.0007, weight_decay=0.05)
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.0007, total_steps=steps, pct_start=0.12
    )
    best = float("inf")
    start = time.monotonic()
    trace = []
    for step, ids in enumerate(choices, 1):
        model.train()
        opt.zero_grad(set_to_none=True)
        loss = objective(model, x[ids], y[ids], True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1)
        opt.step()
        sched.step()
        if step % 25 == 0 or step == steps:
            model.eval()
            with torch.no_grad():
                dev = objective(model, vx, vy).item()
            trace.append([step, loss.item(), dev])
            if dev < best:
                best = dev
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
                }
            if time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        arm=arm,
        fold=fold,
        steps=step,
        batch=batch,
        minimum=best,
        trace=trace,
        training=int(keep.sum()),
        validation=len(vx),
    )
