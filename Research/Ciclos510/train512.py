"""Un reloj que deja de actualizarse y una lectura longitudinal de llegada."""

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
        self.inp = nn.Sequential(nn.Linear(420, 96), nn.LayerNorm(96), nn.SiLU())
        self.cells = nn.GRU(96, 96, num_layers=2, batch_first=True, dropout=0.18)

        def head(n):
            return nn.Sequential(
                nn.Linear(288, 112), nn.SiLU(), nn.Dropout(0.18), nn.Linear(112, n)
            )

        self.clock = head(77)
        self.arrival = head(3)

    def forward(self, x):
        z = ((x - self.center) / self.scale).clamp(-5, 5)
        # El RGB ausente toma el valor medio de entrenamiento en coordenadas normalizadas.
        area = z[:, :, 248:364].reshape(len(x), 19, 29, 4)
        present = x[:, :, 251:364:4] > 0.5
        if self.training and self.arm >= 2:
            # Misma máscara para el par de control y recuperación, fija a lo largo de la toma.
            n = (len(x) + 1) // 2
            keep = (
                torch.rand(n, 1, 29, device=x.device)
                > torch.rand(n, 1, 1, device=x.device) * 0.32
            )
            present = present & keep.repeat(2, 1, 1)[: len(x)]
        cells = torch.cat(
            (area[:, :, :, :3] * present.unsqueeze(-1), present.unsqueeze(-1).float()),
            -1,
        ).flatten(2)
        z = torch.cat((z[:, :, :248], cells, z[:, :, 364:]), 2)
        h, _ = self.cells(self.inp(z))
        # Los brazos pares cierran al prefijo 7,75 s; los impares al 8,25 s.
        stop = 14 + self.arm % 2
        a = h[:, stop]
        fixed = self.clock(
            torch.cat((a, h[:, 10 : stop + 1].mean(1), a - h[:, stop - 3]), 1)
        )
        tail = h[:, 15:]
        dyn = self.arrival(torch.cat((tail, tail - h[:, 12:16], tail - h[:, 10:11]), 2))
        side = fixed[:, None, :1].expand(-1, 4, -1)
        return torch.cat((dyn[:, :, :2], side, dyn[:, :, 2:]), 2), fixed[
            :, None, 1:
        ].expand(-1, 4, -1)


def objective(model, x, y, paired=False):
    v, t = model(x)
    target = y[:, 0]
    event = (target > 0).float()
    late = (target >= 8).float()
    curve = y[:, 35::2]
    arrived = (curve >= 0.9 - 1e-6).float()
    bce = F.binary_cross_entropy_with_logits
    loss = bce(v[:, :, 0], event[:, None].expand(-1, 4), reduction="none")
    loss = loss + bce(v[:, :, 1], arrived, reduction="none")
    loss = loss + 0.25 * F.smooth_l1_loss(
        v[:, :, 3], ((0.9 - curve) * 20).clamp(-3, 5), beta=0.3, reduction="none"
    )
    side = bce(v[:, 0, 2], late, reduction="none")
    binid = ((target - 0.5) * 8).floor().long().clamp(0, 75)
    point = t[:, 0].softmax(-1) @ model.bins
    loc = F.cross_entropy(t[:, 0], binid, reduction="none")
    err = F.smooth_l1_loss(point, target, beta=0.22, reduction="none")
    # Penaliza también el sesgo común del grupo cercano a ocho.
    near = event * ((target - 8).abs() <= 1).float()
    bias = ((point - target) * near).sum() / near.sum().clamp_min(1)
    score = (
        loss.mean()
        + (event * (1.7 * side + 0.32 * loc + 0.8 * err)).mean()
        + 0.2 * bias.square()
    )
    if paired:
        n = len(x) // 2
        visible = (x[:n] - x[n:]).abs().mean(-1).cumsum(1)[:, 15:] > 1e-4
        sep = F.relu(1.2 - v[:n, :, 1] + v[n:, :, 1])
        score = score + 0.38 * (sep * visible * arrived[:n]).mean()
    return score


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    torch.manual_seed(51200 + index)
    x, y = data["entrena"]
    vx, vy = data["verifica"]
    keep = (y[:, 2] > 0) & (y[:, 3] != fold)
    model = Model(arm).to(device)
    model.center.copy_(x[keep].mean((0, 1)))
    model.scale.copy_(x[keep].std((0, 1)).clamp_min(0.005))
    ids = torch.arange(len(x), device=device)
    good = vy[:, 2] > 0
    vx, vy = vx[good], vy[good]
    active = ids[keep & (y[:, 0] > 0)]
    active = active[keep[active + 3] & keep[active + 6]]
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
