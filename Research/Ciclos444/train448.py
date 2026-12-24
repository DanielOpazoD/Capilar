"""Decodificación temporal conjunta de avance, cruce y duración."""

import time

import torch
from torch import nn
from torch.nn import functional as F

LEVELS = (0.60, 0.70, 0.75, 0.80, 0.85, 0.885, 0.90, 0.95)


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.register_buffer("center", torch.zeros(124))
        self.register_buffer("scale", torch.ones(124))
        self.register_buffer("levels", torch.tensor(LEVELS))
        self.conv = nn.Sequential(
            nn.Conv1d(124, 48, 5, padding=2),
            nn.SiLU(),
            nn.Conv1d(48, 48, 3, padding=2, dilation=2),
            nn.SiLU(),
            nn.Dropout1d(0.12),
            nn.Conv1d(48, 32, 3, padding=4, dilation=4),
            nn.SiLU(),
        )
        self.context = nn.Sequential(
            nn.Flatten(), nn.Linear(32 * 10, 64), nn.SiLU(), nn.Dropout(0.24)
        )
        self.states = nn.Sequential(
            nn.Conv1d(96, 32, 1), nn.SiLU(), nn.Conv1d(32, 8, 1)
        )
        self.readout = nn.Sequential(
            nn.Linear(64 + 32 + 32, 64), nn.SiLU(), nn.Dropout(0.15), nn.Linear(64, 6)
        )

    def forward(self, x):
        z = ((x - self.center) / self.scale).clamp(-5, 5)
        h = self.conv(z.transpose(1, 2))
        g = self.context(F.avg_pool1d(h, 4, 4, ceil_mode=True))
        l = self.states(torch.cat([h, g[:, :, None].expand(-1, -1, 38)], 1))
        pooled = torch.cat([g, h.mean(2), h[:, :, 28:].mean(2)], 1)
        return self.readout(pooled), l


def objective(model, x, y, n=0):
    raw, logits = model(x)
    t = y[:, 1]
    event = (t > 0).float()
    short = ((t > 0) & (t < 8)).float()
    labels = torch.stack((event, (t >= 8).float(), y[:, 2], short), 1)
    ce = F.binary_cross_entropy_with_logits(raw[:, :4], labels, reduction="none")
    cost = 2 * ce[:, 0] + ce[:, 1] + 0.65 * ce[:, 2] + ce[:, 3]
    cost += event * F.smooth_l1_loss(raw[:, 4] + 6, t, beta=0.25, reduction="none")
    cost += short * F.smooth_l1_loss(raw[:, 5] + 6, t, beta=0.25, reduction="none")
    loss = cost.mean()
    if model.arm:
        truth = (y[:, None, 9:] >= model.levels[None, :, None] - 1e-6).float()
        # Puntuación por nivel y tiempo. El brazo 1 solo supervisa el 90 %.
        ce = F.binary_cross_entropy_with_logits(logits, truth, reduction="none")
        loss = loss + 1.6 * ce[:, 6].mean()
        if model.arm >= 2:
            probs = logits.sigmoid()
            loss = (
                loss
                + 3 * ce.mean()
                + 0.6 * (probs[:, 1:] - probs[:, :-1]).relu().mean()
                + 0.6 * (probs[:, :, :-1] - probs[:, :, 1:]).relu().mean()
            )
    if n and model.arm == 3:
        a, b = raw[:n, 0], raw[n : 2 * n, 0]
        loss = (
            loss
            + (
                (1 - y[:n, 4]) * F.softplus(0.6 + b - a)
                + 0.8 * a.sigmoid() * b.sigmoid()
            ).mean()
        )
    return loss


def train(index, data, device, steps, batch, limit):
    fold = index % 4
    arm = index // 4
    torch.manual_seed(44801 + fold)

    def select(group):
        x, y = data[group]
        keep = (y[:, 0] != fold) & (y[:, 3] == 1)
        assert torch.all(y[keep, 0] != fold)
        return x, y, keep

    x, y, keep = select("entrena")
    vx, vy, vkeep = select("verifica")
    vx, vy = vx[vkeep], vy[vkeep]
    anchors = torch.where(keep & (y[:, 1] > 0))[0]
    anchors = anchors[keep[y[anchors, 5].long()]]
    assert torch.all(y[anchors, 5] >= 0) and torch.all(y[y[anchors, 5].long(), 2] == 1)
    valid = torch.where(keep)[0]
    model = Model(arm).to(device)
    model.center.copy_(x[valid].mean((0, 1)))
    model.scale.copy_(x[valid].std((0, 1)).clamp_min(0.005))
    opt = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.04)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.001, total_steps=steps, pct_start=0.12
    )
    trace = []
    start = time.monotonic()
    best = float("inf")
    n = batch // 4
    for step in range(1, steps + 1):
        model.train()
        p = anchors[torch.randint(len(anchors), (n,), device=device)]
        ids = torch.cat(
            (
                p,
                y[p, 5].long(),
                valid[torch.randint(len(valid), (batch - 2 * n,), device=device)],
            )
        )
        opt.zero_grad(set_to_none=True)
        loss = objective(model, x[ids], y[ids], n)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        schedule.step()
        if step % 50 == 0 or step == steps:
            model.eval()
            with torch.no_grad():
                dev = objective(model, vx, vy).item()
            trace.append([step, loss.item(), dev])
            if dev < best:
                best = dev
                state = {
                    k: t.detach().cpu().numpy().copy()
                    for k, t in model.state_dict().items()
                }
            if time.monotonic() - start > limit:
                break
    return state, {
        "index": index,
        "arm": arm,
        "fold": fold,
        "steps": step,
        "batch": batch,
        "minimum": best,
        "trace": trace,
        "training": len(valid),
        "validation": len(vx),
    }
