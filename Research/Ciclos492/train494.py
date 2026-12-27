"""Dos torres sin parámetros comunes. Evidencia de cruce por ventana y tiempo condicional."""

import time
import torch
from torch import nn
from torch.nn import functional as F


class Tower(nn.Module):
    """La salida i de cada filtro solo ve las entradas 0..i del tensor."""

    def __init__(self, width):
        super().__init__()
        self.first = nn.Conv1d(248, width, 1)
        self.layers = nn.ModuleList(
            [
                nn.Sequential(
                    nn.Conv1d(width, width, 3, dilation=d),
                    nn.SiLU(),
                    nn.Dropout1d(0.10),
                    nn.Conv1d(width, width, 1),
                )
                for d in (1, 2, 4, 8, 4)
            ]
        )

    def forward(self, x):
        h = F.silu(self.first(x))
        for block in self.layers:
            h = h + block(F.pad(h, (2 * block[0].dilation[0], 0)))
        return h


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.register_buffer("center", torch.zeros(124))
        self.register_buffer("scale", torch.ones(124))
        self.register_buffer("bins", torch.arange(76) / 8 + 0.5625)
        self.detect = Tower(56)
        self.date = Tower(72)
        # Cuatro plazos, recuperación fraccional y evidencia terminal.
        self.confirm = nn.Conv1d(56, 5, 1)
        self.status = nn.Sequential(
            nn.Linear(56 * 4, 88), nn.SiLU(), nn.Dropout(0.16), nn.Linear(88, 3)
        )
        self.clock = nn.Sequential(
            nn.Linear(72 * 6, 144), nn.SiLU(), nn.Dropout(0.18), nn.Linear(144, 77)
        )

    def inputs(self, x):
        temporal = x[:, :, :248].reshape(-1, 38, 124)
        y = ((temporal - self.center) / self.scale).clamp(-5, 5)
        patch = x[:, :, 248:]
        v = patch[:, :, :116].reshape(-1, 19, 29, 4)
        colors, ok = v[:, :, :, :3], v[:, :, :, 3]
        # Diferencias con la falange y cambios en la misma posición a 0,5 y 1 s.
        ref = colors[:, :, 25:].sum(2, keepdim=True) / ok[:, :, 25:].sum(
            2, keepdim=True
        ).unsqueeze(-1).clamp_min(1)
        d = ((colors - ok[..., None] * ref) * 12).clamp(-6, 6)
        value = 0.75 * d[..., 1] + 0.25 * d[..., 0] - d[..., 2]

        def shift(k):
            return F.pad(
                (value[:, k:] - value[:, :-k]) * ok[:, k:] * ok[:, :-k], (0, 0, k, 0)
            )

        local = torch.stack((value, shift(1), shift(2), ok), -1).flatten(2)
        spatial = torch.cat((local, patch[:, :, 116:].clamp(-3, 3)), 2)
        return torch.cat((y, spatial.repeat_interleave(2, 1)), 2).transpose(1, 2)

    def forward(self, x):
        u = self.inputs(x)
        h = self.detect(u)
        w = self.confirm(h)
        tail = h[:, :, 34:].mean(2)
        mid = h[:, :, 28:32].mean(2)
        event = self.status(torch.cat((tail, mid, tail - mid, h.mean(2)), 1))
        p = self.date(u)
        time = self.clock(
            torch.cat(
                (
                    F.adaptive_avg_pool1d(p, 4).flatten(1),
                    p[:, :, 29:32].mean(2),
                    p[:, :, 34:].mean(2),
                ),
                1,
            )
        )
        return event, w, time


def moments(a, bins):
    mass = a[:, 1:].softmax(1)
    m = mass[:, :60]
    before = (m * bins[:60]).sum(1) / m.sum(1).clamp_min(1e-8)
    return (
        mass,
        (mass * bins).sum(1),
        before,
        (mass[:, 60:].sum(1) + a[:, 0].sigmoid()) / 2,
    )


def objective(model, x, y, paired=False):
    a, w, c = model(x)
    t = y[:, 0]
    arrived = (t > 0).float()
    late = (t >= 8).float()
    bce = F.binary_cross_entropy_with_logits
    evidence = 2 * bce(a[:, 0], arrived) + 0.65 * bce(a[:, 1], y[:, 1])
    curve = y[:, 4:]
    crossed = (curve >= 0.90).float().cummax(1).values
    evidence += 0.65 * F.smooth_l1_loss(w[:, 4], curve, beta=0.04)
    evidence += 0.65 * F.smooth_l1_loss(
        a[:, 2], ((curve[:, -1] - curve[:, -5]) * 25).clamp(-1, 2), beta=0.15
    )
    for j in range(4):
        # En el instante actual se pregunta si ya había cruzado 0, 2, 4 o 6 pasos antes.
        evidence += 0.45 * bce(w[:, j, 2 * j :], crossed[:, : 38 - 2 * j])
    if paired:
        n = len(x) // 2
        distinguish = (x[:n, -4:] - x[n:, -4:]).abs().mean((1, 2)) > 1e-4
        evidence += 0.7 * (distinguish * F.relu(1 - a[:n, 0] + a[n:, 0])).mean()
        evidence += 0.5 * (y[:, 1] * a[:, 0].sigmoid().square()).mean()
    p, mean, before, side = moments(c, model.bins)
    label = ((t - 0.5) * 8).floor().long().clamp(0, 75)
    nll = F.cross_entropy(c[:, 1:], label, reduction="none")
    truth = (model.bins[None] + 0.0625 > t[:, None]).float()
    crps = (p.cumsum(1) - truth).square().sum(1) / 8
    dur = F.smooth_l1_loss(mean, t, beta=0.22, reduction="none")
    short = F.smooth_l1_loss(before, t, beta=0.22, reduction="none") * (1 - late)
    time = (
        0.45 * nll
        + crps
        + dur
        + 0.65 * short
        + (side - late).square()
        + bce(c[:, 0], late, reduction="none")
    )
    return evidence + (arrived * time).sum() / arrived.sum().clamp_min(1)


def sample_weights(t, arm):
    # Cada familia recibe una mezcla distinta conservando las dos variantes de control.
    table = t.new_tensor(
        [[1, 1, 1, 1, 1], [1, 1, 1, 1, 1], [2, 2, 1, 0.5, 0.5], [0.5, 0.5, 1, 2, 2]]
    )
    g = (t >= 6).long() + (t >= 7.5).long() + (t >= 8).long() + (t > 8.5).long()
    if arm == 0:
        return torch.ones_like(t)
    counts = torch.bincount(g, minlength=5)
    return table[arm, g] / counts[g].clamp_min(1)


def train(index, data, device, steps, batch, limit):
    arm = index // 4
    fold = index % 4
    torch.manual_seed(49400 + fold)
    x, y = data["entrena"]
    assert batch % 2 == 0
    assert torch.all(y[:, 0].view(-1, 9)[:, :3] > 0) and torch.all(
        y[:, 1].view(-1, 9)[:, 3:6] == 1
    )
    ids = torch.arange(len(y), device=device)
    keep = (y[:, 2] > 0) & (y[:, 3] != fold)
    pos = ids[
        (y[:, 0] > 0) & keep & keep[(ids + 3) % len(ids)] & keep[(ids + 6) % len(ids)]
    ]
    assert len(pos) > 0
    weights = sample_weights(y[pos, 0], arm)
    sel = pos[torch.multinomial(weights, batch * steps // 2, replacement=True)].reshape(
        steps, -1
    )
    controls = sel + 3 + 3 * (torch.rand_like(sel.float()) < 0.28).long()
    choices = torch.cat((sel, controls), 1)
    vx, vy = data["verifica"]
    ok = vy[:, 2] > 0
    vx, vy = vx[ok], vy[ok]
    model = Model(arm).to(device)
    tr = x[keep, :, :248].reshape(-1, 38, 124)
    model.center.copy_(tr.mean((0, 1)))
    model.scale.copy_(tr.std((0, 1)).clamp_min(0.005))
    opt = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.05)
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.001, total_steps=steps, pct_start=0.12
    )
    trace = []
    best = float("inf")
    start = time.monotonic()
    for step in range(1, steps + 1):
        model.train()
        ids = choices[step - 1]
        opt.zero_grad(set_to_none=True)
        loss = objective(model, x[ids], y[ids], True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1)
        opt.step()
        sched.step()
        if step % 50 == 0 or step == steps:
            model.eval()
            with torch.no_grad():
                dev = objective(model, vx, vy).item()
            trace.append([step, loss.item(), dev])
            if dev < best:
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
                }
                best = dev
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
