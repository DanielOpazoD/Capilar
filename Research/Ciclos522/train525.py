"""Aprender la contribución de cada celda y reconstruir su contraste sin compresión."""

import time
import torch
from torch import nn
from torch.nn import functional as F


def spatial(x):
    a = x[:, :, 248:364].reshape(len(x), 19, 29, 4)
    ok = a[..., 3:] > 0.5
    rgb = a[..., :3] * ok
    ref = rgb[:, :, 25:].sum(2, keepdim=True) / ok[:, :, 25:].sum(
        2, keepdim=True
    ).clamp_min(1)
    valid = ok[:, :, :25] & ok[:, :, 25:].any(2, keepdim=True)
    return ((rgb[:, :, :25] - ref) * valid * 50).clamp(-8, 8), valid


def perturb(obs, xy):
    """Intervenciones al azar independientes del desenlace y de la codificación."""
    b = len(obs)
    rand = lambda: torch.rand((b, 1, 1, 1), device=obs.device)
    x = xy[:, 0].view(1, 1, -1, 1)
    y = xy[:, 1].view(1, 1, -1, 1)
    t = torch.arange(19, device=obs.device).view(1, -1, 1, 1)
    dt = (t - rand() * 18) / (1.5 + rand() * 6)
    cx = 2 * rand() - 1
    cy = 2 * rand() - 1
    kernel = (1 - dt.abs()).clamp_min(0) * torch.exp(
        -((x - cx) ** 2 + (y - cy) ** 2) / (0.12 + 0.50 * rand())
    )
    kind = (rand() * 4).long()
    shade = (rand() * 2 - 1) * 6
    color = torch.tensor([0.65, 1.0, 0.8], device=obs.device)
    offset = torch.where(
        kind == 1,
        shade.expand_as(obs),
        torch.where(kind == 2, (2 + rand() * 5) * color, obs.roll(6, 2) - obs),
    )
    modified = (obs + kernel * offset * (kind > 0)).clamp(-8, 8)
    delta = (modified - obs).abs().mean(-1, keepdim=True)
    label = torch.where(delta > 0.30, kind, 0).squeeze(-1)
    return modified, label


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.register_buffer("center", torch.zeros(420))
        self.register_buffer("scale", torch.ones(420))
        self.register_buffer("bins", torch.arange(76) / 8 + 0.5625)
        coord = torch.linspace(-1, 1, 5)
        grid = torch.cartesian_prod(coord, coord)
        self.register_buffer(
            "xy", torch.cat([grid, grid.square().sum(-1, keepdim=True)], 1)
        )
        self.cell = nn.Sequential(
            nn.Linear(22, 32), nn.SiLU(), nn.Linear(32, 16), nn.SiLU()
        )
        self.restore = nn.Linear(16, 3)
        self.focus = nn.Linear(16, 4)
        dist = torch.cdist(grid, grid)
        self.register_buffer("neighbors", ((dist > 0) & (dist < 0.72)).float())
        self.inp = nn.Sequential(
            nn.Linear(248 + 16 + 3 + 1, 96), nn.LayerNorm(96), nn.SiLU()
        )
        self.cells = nn.GRU(96, 96, num_layers=2, batch_first=True, dropout=0.18)

        def head(n):
            return nn.Sequential(
                nn.Linear(288, 112), nn.SiLU(), nn.Dropout(0.18), nn.Linear(112, n)
            )

        self.clock = head(77)
        self.arrival = head(3)

    def pool(self, x, augment=False):
        obs, ok = spatial(x)
        if augment:
            obs, label = perturb(obs, self.xy)
            obs = obs * ok
        else:
            label = None
        avg = obs.cumsum(1) / ok.cumsum(1).clamp_min(1)
        prev = F.pad(obs[:, :-1], (0, 0, 0, 0, 1, 0))
        both = ok & F.pad(ok[:, :-1], (0, 0, 0, 0, 1, 0))
        motion = (obs - prev) * both
        context = obs.sum(2, keepdim=True) / ok.sum(2, keepdim=True).clamp_min(1)
        # Para las primeras 16 ventanas el contexto futuro también termina en 8,25 s.
        # En la cola cada confirmación se limita a las muestras ya disponibles.
        look = torch.cat((motion[:, 1:16], torch.zeros_like(motion[:, 15:])), 1)
        look = look * (self.arm // 2)
        nearby = self.neighbors @ obs / (self.neighbors @ ok.float()).clamp_min(1)
        features = torch.cat(
            [
                obs,
                motion,
                avg,
                obs - context,
                self.xy.expand(*obs.shape),
                ok.float(),
                look,
                obs - nearby,
            ],
            -1,
        )
        h = self.cell(features)
        logits = self.focus(h)
        clean = (obs + self.restore(h)).clamp(-8, 8)
        # El resultado global no puede redirigir la atención por el gradiente.
        p = logits.softmax(-1)[..., :1].detach()
        trust = (0.03 + 0.97 * p.square()) if self.arm % 2 else torch.ones_like(p)
        weights = trust * ok
        w = weights / weights.sum(2, keepdim=True).clamp_min(1e-6)
        pooled = (torch.cat([h, clean], -1) * w).sum(2)
        return (
            torch.cat([pooled, ok.float().mean(2)], -1),
            clean,
            w.squeeze(-1),
            logits,
            label,
        )

    def forward(self, x, details=False, augment=False):
        z = ((x[:, :, :248] - self.center[:248]) / self.scale[:248]).clamp(-5, 5)
        reg, clean, w, logits, label = self.pool(x, augment)
        h, _ = self.cells(self.inp(torch.cat((z, reg), -1)))
        # Misma longitud de prefijo para los cuatro brazos.
        a = h[:, 15]
        fixed = self.clock(torch.cat((a, h[:, 10:16].mean(1), a - h[:, 12]), 1))
        tail = h[:, 15:]
        dyn = self.arrival(torch.cat((tail, tail - h[:, 12:16], tail - h[:, 10:11]), 2))
        side = fixed[:, None, :1].expand(-1, 4, -1)
        out = (
            torch.cat((dyn[:, :, :2], side, dyn[:, :, 2:]), 2),
            fixed[:, None, 1:].expand(-1, 4, -1),
        )
        return (*out, clean, w, logits, label) if details else out


def objective(model, x, y, paired=False, teacher=None):
    v, t, clean, w, logits, label = model(x, True, augment=teacher is not None)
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
    if teacher is not None:
        art = F.cross_entropy(
            logits.reshape(-1, 4), label.reshape(-1), reduction="none"
        ).view_as(label)
        support = spatial(x)[1].squeeze(-1)
        mass = support * (1 + 10 * (label > 0).float())
        score = score + 0.45 * (mass * art).sum() / mass.sum().clamp_min(1)
        # Objetivo de restauración emparejado con RGB de la misma toma.
        # La señal sin pérdida aparece solo en la pérdida del entrenamiento.
        goal, mask = spatial(teacher)
        valid = mask & spatial(x)[1]
        pix = F.smooth_l1_loss(clean, goal, reduction="none", beta=0.15)
        score = score + 0.45 * (pix * valid).sum() / (3 * valid.sum()).clamp_min(1)
    return score


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    torch.manual_seed(52500 + fold)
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
    # Los archivos de cada desenlace se agrupan como RGB, CRF18, CRF28.
    table = ids - ids % 3
    assert torch.all(y[:, 0] == y[table, 0]) and torch.all(y[:, 1] == y[table, 1])
    active = active[
        keep[table[active]] & keep[table[active + 3]] & keep[table[active + 6]]
    ]
    weights = torch.ones_like(y[active, 0])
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
        loss = objective(model, x[ids], y[ids], True, x[table[ids]])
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
