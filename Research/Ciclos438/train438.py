"""Dos continuaciones de una misma historia. Una sola toma en inferencia."""

import time

import torch
from torch import nn
from torch.nn import functional as F


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.register_buffer("center", torch.zeros(146))
        self.register_buffer("scale", torch.ones(146))
        self.history = nn.Sequential(
            nn.Conv1d(124, 48, 5, padding=2),
            nn.SiLU(),
            nn.Conv1d(48, 32, 3, stride=2, padding=1),
            nn.SiLU(),
            nn.Flatten(),
            nn.Linear(32 * 12, 64),
            nn.SiLU(),
            nn.Dropout(0.20),
            nn.Linear(64, 2 * 14 * 26),
        )
        self.tail = nn.Sequential(
            nn.Conv1d(26 * 3, 32, 3, padding=1),
            nn.SiLU(),
            nn.Conv1d(32, 24, 3, padding=1),
            nn.SiLU(),
        )
        self.summary = nn.Sequential(nn.Linear(22, 32), nn.SiLU(), nn.Dropout(0.18))
        self.reader = nn.Sequential(
            nn.Linear(32 + 24 * 2 + 6, 48),
            nn.SiLU(),
            nn.Dropout(0.24),
            nn.Linear(48, 11),
        )

    def generate(self, x):
        # No se suministran resúmenes ni observaciones de las últimas 14 ventanas al generador.
        z = ((x - self.center) / self.scale).clamp(-4, 4)
        points = torch.cat((z[:, :, 36:49], z[:, :, 80:93]), 2)
        base = points[:, 21:24].mean(1, keepdim=True)
        pred = self.history(z[:, :24, :124].transpose(1, 2)).reshape(-1, 2, 14, 26)
        return z, points[:, 24:], base[:, None] + pred

    def forward(self, x, details=False):
        z, obs, pred = self.generate(x)
        # Las diferencias no pueden cambiar los objetivos que intenta imitar el generador.
        pos, neg = pred.detach().unbind(1)
        a, b = obs - pos, obs - neg
        diff = (b.abs() - a.abs()).mean(2)
        delta = (pos - neg).abs().mean(2)
        stats = torch.stack(
            [
                d[:, i:j].mean(1)
                for d in (diff, delta)
                for i, j in ((0, 5), (5, 10), (10, 14))
            ],
            1,
        )
        cf = float(self.arm >= 2)
        feat = self.tail(torch.cat([obs, cf * a, cf * b], 2).transpose(1, 2))
        tissue = torch.cat([feat.mean(2), feat.amax(2)], 1)
        pool = self.summary(z[:, 0, 124:])
        logits = self.reader(
            torch.cat([pool, tissue * float(self.arm > 0), cf * stats], 1)
        )
        if details:
            return logits, obs, pred
        return torch.cat([logits, stats], 1)


def targets(x, y):
    t = y[:, 1]
    prior, alt = x[:, 0, 144], x[:, 0, 145]
    short = (t > 0) & (t < 8)
    e0, e1 = (prior - t).abs(), (alt - t).abs()
    a = short & (prior > 0) & (prior < 8) & (e0 < 0.5)
    b = short & (alt > 0) & (alt < 8) & (e1 < 0.5)
    return torch.stack(
        [
            t > 0,
            short,
            t >= 8,
            y[:, 2] > 0,
            a,
            b,
            (a & ~b) | (short & (e1 > e0 + 0.10)),
            (b & ~a) | (short & (e0 > e1 + 0.10)),
            t >= 8,
        ],
        1,
    ).float()


def objective(model, x, y, n=0):
    logits, obs, pred = model(x, True)
    target = targets(x, y)
    t = y[:, 1]
    ce = F.binary_cross_entropy_with_logits(logits[:, :9], target, reduction="none")
    cost = 1.8 * ce[:, 0] + ce[:, 1] + ce[:, 2] + 0.6 * ce[:, 3] + ce[:, 4:6].sum(1)
    cost = (
        cost
        + target[:, 1] * ((1 + 2 * target[:, 6:8]) * ce[:, 6:8]).sum(1)
        + target[:, 0] * ce[:, 8]
    )
    for head, mask in [(9, target[:, 1]), (10, target[:, 0])]:
        cost = cost + 0.40 * mask * F.smooth_l1_loss(
            logits[:, head] + 7, t, reduction="none", beta=0.30
        )
    loss = cost.mean()
    if n and model.arm >= 2:
        twin = torch.stack((obs[:n], obs[n : 2 * n]), 1)
        # Hay dos continuaciones supervisadas tanto para el prefijo real como para su control.
        desired = torch.cat((twin, twin), 0)
        loss = loss + 2.5 * F.smooth_l1_loss(pred[: 2 * n], desired, beta=0.20)
        effect = pred[: 2 * n, 0] - pred[: 2 * n, 1]
        loss = loss + F.smooth_l1_loss(effect, desired[:, 0] - desired[:, 1], beta=0.04)
        if model.arm == 3:
            pos, neg = logits[:n, 0], logits[n : 2 * n, 0]
            rank = F.softplus(1 + neg - pos)
            loss = (
                loss
                + (
                    0.9 * (1 - 0.75 * y[:n, 4]) * rank
                    + 0.8 * neg.sigmoid() * pos.sigmoid()
                ).mean()
            )
    return loss


def train(index, data, device, steps, batch, limit):
    fold = index % 4
    arm = index // 4
    torch.manual_seed(43801 + fold)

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
