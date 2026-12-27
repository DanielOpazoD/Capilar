"""Cuatro memorias temporales. Cada prefijo usa solamente su historia de características."""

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
        self.inp = nn.Linear(172 if arm == 0 else 420, 72)
        self.cells = nn.GRU(72, 72, num_layers=2, batch_first=True, dropout=0.18)
        self.gate = nn.Linear(72, 1)
        self.out = nn.Sequential(
            nn.Linear(72 * 3, 96), nn.SiLU(), nn.Dropout(0.20), nn.Linear(96, 80)
        )

    def forward(self, x):
        z = ((x - self.center) / self.scale).clamp(-5, 5)
        if self.arm == 0:
            z = z[:, :, 248:]
        h, _ = self.cells(F.silu(self.inp(z)))
        w = 0.03 + self.gate(h).sigmoid()
        memory = (h * w).cumsum(1) / w.cumsum(1)
        delta = h[:, 15:] - h[:, 12:16]
        out = self.out(torch.cat((h[:, 15:], memory[:, 15:], delta), 2))
        return out[:, :, :4], out[:, :, 4:]


def objective(model, x, y, paired=False):
    v, t = model(x)
    target = y[:, 0]
    event = (target > 0).float()
    late = (target >= 8).float()
    curve = y[:, 35::2]
    assert curve.shape[1] == 4
    arrived = (curve >= 0.90 - 1e-6).float()
    bce = F.binary_cross_entropy_with_logits
    # Se distingue «ya llegó» de «llegará antes del fin de la toma».
    loss = bce(v[:, :, 0], event[:, None].expand(-1, 4), reduction="none")
    loss += 0.85 * bce(v[:, :, 1], arrived, reduction="none")
    residual = (0.9 - curve) * 20.0
    loss += 0.22 * F.smooth_l1_loss(
        v[:, :, 3], residual.clamp(-3, 5), beta=0.3, reduction="none"
    )
    side = bce(v[:, :, 2], late[:, None].expand(-1, 4), reduction="none")
    if model.arm == 3:
        side = side * torch.where(((target >= 7) & (target < 8))[:, None], 1.7, 1.0)
    binid = ((target - 0.5) * 8).floor().long().clamp(0, 75)
    loc = F.cross_entropy(
        t.transpose(1, 2), binid[:, None].expand(-1, 4), reduction="none"
    )
    time = t.softmax(-1) @ model.bins
    err = F.smooth_l1_loss(
        time, target[:, None].expand(-1, 4), beta=0.25, reduction="none"
    )
    weights = x.new_tensor([0.35, 0.50, 0.85, 1.0])
    total = loss + event[:, None] * (1.45 * side + 0.28 * loc + 0.65 * err)
    score = (weights * total).sum(1).mean() / weights.sum()
    if paired and model.arm >= 1:
        n = len(y) // 2
        # El margen solo se exige si los dos prefijos ya difieren.
        visible = (x[:n] - x[n:]).abs().mean(-1).cumsum(1)[:, 15:] > 1e-4
        sep = F.relu(1.2 - v[:n, :, 1] + v[n:, :, 1])
        score += 0.35 * (sep * visible * arrived[:n]).mean()
    return score


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    torch.manual_seed(50500 + index)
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
    if arm >= 2:
        weights += 2 * ((y[active, 0] - 7.75).abs() <= 0.75)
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
        if step % 40 == 0 or step == steps:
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
