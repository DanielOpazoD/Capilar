"""Distribución de tiempos y dos expertos según la degradación observada."""

import time
import torch
from torch import nn
from torch.nn import functional as F


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.register_buffer("center", torch.zeros(124))
        self.register_buffer("scale", torch.ones(124))
        self.register_buffer("grid", 0.5 + 0.25 * torch.arange(38))
        self.register_buffer(
            "levels", torch.tensor([0.60, 0.75, 0.80, 0.85, 0.885, 0.90, 0.93, 0.95])
        )
        self.encoder = nn.Sequential(
            nn.Conv1d(124, 56, 3, padding=1),
            nn.SiLU(),
            nn.Conv1d(56, 48, 5, padding=4, dilation=2),
            nn.SiLU(),
            nn.Dropout1d(0.10),
            nn.Conv1d(48, 40, 5, padding=8, dilation=4),
            nn.SiLU(),
        )
        self.context = nn.Sequential(
            nn.Flatten(), nn.Linear(400, 80), nn.SiLU(), nn.Dropout(0.20)
        )
        self.states = nn.Sequential(
            nn.Conv1d(120, 48, 1), nn.SiLU(), nn.Conv1d(48, 8, 1)
        )
        self.quality = nn.Sequential(nn.Linear(160, 32), nn.SiLU(), nn.Linear(32, 1))
        self.head = nn.Sequential(
            nn.Linear(160, 80), nn.SiLU(), nn.Dropout(0.16), nn.Linear(80, 2 * 42)
        )

    def forward(self, x):
        h = self.encoder(((x - self.center) / self.scale).clamp(-5, 5).transpose(1, 2))
        g = self.context(F.avg_pool1d(h, 4, 4, ceil_mode=True))
        local = self.states(torch.cat((h, g[:, :, None].expand(-1, -1, 38)), 1))
        f = torch.cat((g, h.mean(2), h[:, :, 28:].mean(2)), 1)
        q = self.quality(f)
        experts = self.head(f).reshape(-1, 2, 42)
        w = q.sigmoid().detach() if self.arm else torch.zeros_like(q)
        out = experts[:, 0] * (1 - w) + experts[:, 1] * w
        return out, q[:, 0], local


def objective(model, x, y, n=0):
    out, q, states = model(x)
    t = y[:, 1]
    pos = (t > 0).float()
    late = (t >= 8).float()
    real = torch.stack((pos, y[:, 2], late), 1)
    ce = F.binary_cross_entropy_with_logits(out[:, :3], real, reduction="none")
    loss = (2 * ce[:, 0] + ce[:, 1] + pos * ce[:, 2]).mean()
    loss += 0.65 * F.binary_cross_entropy_with_logits(q, y[:, 8])
    label = (y[:, None, 9:] >= model.levels[None, :, None] - 1e-6).float()
    loss += 2 * F.binary_cross_entropy_with_logits(
        states, label
    ) + F.binary_cross_entropy_with_logits(states[:, 5], label[:, 5])
    logits = out[:, 4:]
    truth = torch.softmax(-0.5 * ((model.grid[None, :] - t[:, None]) / 0.23) ** 2, 1)
    distribution = F.cross_entropy(logits, truth, reduction="none")
    direct = F.smooth_l1_loss(out[:, 3] + 6, t, beta=0.25, reduction="none")
    cdf = (logits.softmax(1) - truth).cumsum(1).abs().mean(1)
    emphasis = 1 + 0.6 * (t >= 6).float()
    loss += ((distribution + direct + 3 * cdf) * pos * emphasis).mean()
    if n and model.arm >= 2:
        # El mismo RGB se codifica con dos calidades. Solo el alumno recibe gradiente.
        teacher = out[:n].detach()
        student = out[n : 2 * n]
        match = F.smooth_l1_loss(
            student[:, :2].sigmoid(), teacher[:, :2].sigmoid(), beta=0.1
        )
        kd = F.kl_div(
            student[:, 4:].log_softmax(1), teacher[:, 4:].softmax(1), reduction="none"
        ).sum(1)
        loss += 1.5 * match + 0.55 * (pos[:n] * kd).mean()
    if n and model.arm == 3:
        a, b = out[2 * n : 3 * n, 0], out[3 * n :, 0]
        loss += (
            (1 - y[2 * n : 3 * n, 4]) * F.softplus(0.7 + b - a)
            + a.sigmoid() * b.sigmoid()
        ).mean()
    return loss


def train(index, data, device, steps, batch, limit):
    fold = index % 4
    arm = index // 4
    torch.manual_seed(45201 + fold)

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
    clean = torch.where(keep & (y[:, 0] > 0) & (y[:, 8] == 0))[0]
    clean = clean[keep[clean + 1]]
    assert torch.all(y[clean + 1, 8] == 1) and torch.all(y[clean, 1] == y[clean + 1, 1])
    assert batch % 4 == 0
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
        c = clean[torch.randint(len(clean), (n,), device=device)]
        ids = torch.cat((c, c + 1, p, y[p, 5].long()))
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
