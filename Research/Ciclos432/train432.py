"""Riesgo por reloj. No requiere gemelos ni etiquetas en inferencia."""

import time

import torch
from torch import nn
from torch.nn import functional as F


class Block(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.op = nn.Sequential(
            nn.GroupNorm(4, 32),
            nn.Conv1d(32, 64, 3, dilation=d, padding=d),
            nn.GLU(1),
            nn.Dropout(0.18),
            nn.Conv1d(32, 32, 1),
        )

    def forward(self, x):
        return x + self.op(x)


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.register_buffer("center", torch.zeros(144))
        self.register_buffer("scale", torch.ones(144))
        self.scores = nn.Sequential(
            nn.Linear(20, 48), nn.SiLU(), nn.Dropout(0.15), nn.Linear(48, 32)
        )
        self.encoder = nn.Sequential(
            nn.Conv1d(124, 32, 1), Block(1), Block(3), Block(6), Block(2)
        )
        self.local = nn.Sequential(nn.Linear(14, 24), nn.SiLU(), nn.Linear(24, 12))
        self.read = nn.Sequential(
            nn.Linear(32 + 32 * 3 + 24, 72),
            nn.SiLU(),
            nn.Dropout(0.22),
            nn.Linear(72, 40),
            nn.SiLU(),
            nn.Linear(40, 11),
        )

    def forward(self, x):
        z = ((x - self.center) / self.scale).clamp(-4, 4)
        # Dos representaciones de cada uno de 13 puntos. Se conserva la extensión
        # mediante la media y se distingue del máximo de activación regional.
        points = torch.stack([z[:, :, 36:49], z[:, :, 80:93]], 3)
        windows = [
            points[:, i:j].mean(1)
            for i, j in (
                (0, 4),
                (6, 12),
                (12, 20),
                (20, 26),
                (26, 30),
                (30, 34),
                (34, 38),
            )
        ]
        desc = self.local(torch.cat(windows, 2))
        area = torch.cat([desc.mean(1), desc.amax(1)], 1)
        h = self.encoder(z[:, :, :124].transpose(1, 2))
        tissue = torch.cat([h.mean(2), h[:, :, 22:30].mean(2), h[:, :, 30:].mean(2)], 1)
        pooled = self.scores(z[:, 0, 124:])
        return self.read(
            torch.cat(
                [pooled, tissue * float(self.arm >= 1), area * float(self.arm >= 2)], 1
            )
        )


def clocks(x):
    a = x[:, 0, 124:127]
    return torch.cat([a, a[:, :2].mean(1, keepdim=True)], dim=1)


def targets(x, y):
    t = y[:, 1:2]
    pred = clocks(x)
    short = (t > 0) & (t < 8)
    ok = short & (pred > 0) & (pred < 8) & ((pred - t).abs() < 0.5)
    return torch.cat(
        [(t > 0).float(), (t >= 8).float(), ok.float(), y[:, 4:5], y[:, 2:3]], 1
    )


def objective(net, x, y, n=0):
    logits = net(x)
    target = targets(x, y)
    cost = F.binary_cross_entropy_with_logits(logits[:, :8], target, reduction="none")
    loss = (
        1.2 * cost[:, 0]
        + cost[:, 1]
        + 2.5 * cost[:, 2:6].mean(1)
        + 0.25 * cost[:, 6]
        + 0.4 * cost[:, 7]
    )
    # Separar probabilidad de cruce y probabilidad de acertar una vez cruzado.
    t = y[:, 1]
    short = (t > 0) & (t < 8)
    arrived = t > 0
    late = F.binary_cross_entropy_with_logits(
        logits[:, 8], target[:, 1], reduction="none"
    )
    loss = loss + arrived.float() * 0.65 * late
    loss = loss + short.float() * 0.45 * F.smooth_l1_loss(
        logits[:, 9] + 7, t, reduction="none", beta=0.3
    )
    loss = loss + arrived.float() * 0.4 * F.smooth_l1_loss(
        logits[:, 10] + 7, t, reduction="none", beta=0.3
    )
    score = logits[:, :8].sigmoid()
    loss = loss + 1.25 * F.relu(score[:, 2:6] - score[:, :1]).square().mean(1)
    result = loss.mean()
    if n and net.arm == 3:
        # No exigir separar lo que aún no se distingue en los píxeles al T90.
        positive = logits[:n, 0]
        negative = logits[n : 2 * n, 0]
        certainty = 1 - 0.8 * y[:n, 4]
        dual = score[:n, 0] * score[n : 2 * n, 0]
        rank = F.softplus(0.8 + negative - positive)
        result = (
            result
            + 0.65 * (certainty * (rank + dual)).mean()
            + 0.45 * score[n : 2 * n, 2:6].amax(1).square().mean()
        )
    return result


def train(index, data, device, steps, batch, limit):
    fold = index % 4
    arm = index // 4
    torch.manual_seed(43201 + fold)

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
