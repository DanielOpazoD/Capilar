"""Reloj condicional de distribución temporal, con comprobación del último segundo."""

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
        # 76 casillas contiguas. La frontera de 8 s cae entre las 59 y 60 en base cero.
        self.register_buffer("bins", torch.arange(76) / 8 + 0.5625)
        self.temporal = nn.Sequential(
            nn.Conv1d(124, 80, 3, padding=1),
            nn.SiLU(),
            nn.Dropout1d(0.10),
            nn.Conv1d(80, 64, 4, 2, padding=1),
            nn.SiLU(),
        )
        self.local = nn.Sequential(
            nn.Linear(124, 64), nn.SiLU(), nn.Dropout(0.12), nn.Linear(64, 32)
        )
        self.mix = nn.Sequential(
            nn.Conv1d(96, 80, 3, padding=1),
            nn.SiLU(),
            nn.Dropout1d(0.12),
            nn.Conv1d(80, 64, 3, dilation=2, padding=2),
            nn.SiLU(),
        )
        self.context = nn.Sequential(
            nn.Conv1d(64, 64, 3, dilation=4, padding=4), nn.SiLU(), nn.Conv1d(64, 64, 1)
        )
        self.readout = nn.Sequential(
            nn.Linear(64 * 8, 144), nn.SiLU(), nn.Dropout(0.18), nn.Linear(144, 76 + 6)
        )
        self.curve = nn.Conv1d(64, 6, 1)

    def forward(self, x):
        z = x[:, :, :248].reshape(-1, 38, 124)
        y = self.temporal(((z - self.center) / self.scale).clamp(-5, 5).transpose(1, 2))
        patch = x[:, :, 248:]
        a = patch[:, :, :116].reshape(-1, 19, 29, 4)
        b = a[:, :, :, :3]
        ok = a[:, :, :, 3:]
        ref = b[:, :, 25:].sum(2, keepdim=True) / ok[:, :, 25:].sum(
            2, keepdim=True
        ).clamp_min(1)
        d = ((b - ok * ref) * 12).clamp(-6, 6)
        col = 0.75 * d[..., 1] + 0.25 * d[..., 0] - d[..., 2]
        valid = ok[..., 0]
        v = F.pad(
            (col[:, 1:] - col[:, :-1]) * valid[:, 1:] * valid[:, :-1], (0, 0, 1, 0)
        )
        if self.arm == 0:
            diff = d.mean(-1)
        else:
            # Regresar a la misma zona un segundo después. Evitar falsa velocidad al perderla.
            diff = F.pad(
                (col[:, 2:] - col[:, :-2]) * valid[:, 2:] * valid[:, :-2], (0, 0, 2, 0)
            )
        features = torch.stack((col, v, diff, valid), -1).flatten(2)
        f = self.local(
            torch.cat((features, patch[:, :, 116:].clamp(-3, 3)), 2)
        ).transpose(1, 2)
        h = self.mix(torch.cat((y, f), 1))
        h = h + self.context(h)
        # Mantener separadas la vecindad de 8, la cola y la diferencia entre ambas.
        mid = h[:, :, 14:17].mean(-1)
        end = h[:, :, 17:].mean(-1)
        pool = torch.cat(
            (
                F.avg_pool1d(h, 5, 5, ceil_mode=True).flatten(1),
                h[:, :, 11:14].mean(-1),
                mid,
                end,
                end - mid,
            ),
            1,
        )
        return self.readout(pool), self.curve(h).reshape(-1, 3, 2, 19).transpose(
            2, 3
        ).reshape(-1, 3, 38)


def moments(a, bins):
    p = a[:, 6:].softmax(1)
    early = p[:, :60]
    late = p[:, 60:].sum(1)
    time = (bins * p).sum(1)
    # Preguntar por el tiempo bajo la condición explícita de estar antes del límite.
    before = (early * bins[:60]).sum(1) / early.sum(1).clamp_min(1e-8)
    return p, late, time, before


def shift(x, y, delta):
    """Reparametrizar tiempo sin duplicar, truncar o extrapolar la cola a 9,5 s."""

    def resample(series, dt):
        t = 0.5 + dt * torch.arange(series.shape[1], device=x.device)[None]
        split = 8 + delta
        u = torch.where(
            t <= split, t * 8 / split, 8 + (t - split) * 1.5 / (1.5 - delta)
        )
        u = torch.where(t >= 9.5, t, u)
        coord = ((u - 0.5) / dt).clamp(0, series.shape[1] - 1)
        i = coord.long()
        j = torch.arange(len(x), device=x.device)[:, None]
        left = series[j, i]
        return left + (series[j, (i + 1).clamp(max=series.shape[1] - 1)] - left) * (
            coord - i
        ).unsqueeze(2)

    g = resample(
        torch.cat((x[:, :, :248].reshape(-1, 38, 124), y[:, 4:, None]), 2), 0.25
    )
    t = y[:, :1]
    time_new = t + delta * torch.where(t <= 8, t / 8, ((9.5 - t) / 1.5).clamp_min(0))
    return (
        torch.cat(
            (g[:, :, :124].reshape(-1, 19, 248), resample(x[:, :, 248:], 0.5)), 2
        ),
        torch.cat((time_new, y[:, 1:4], g[:, :, 124]), 1),
    )


def objective(model, x, y, aug=False):
    half = len(x) // 2
    if aug and model.arm == 3:
        delta = (torch.rand(half, 1, device=x.device) - 0.5) * 1.10
        delta = torch.where(torch.rand_like(delta) < 0.55, delta, 0.0)
        x, y = shift(x, y, delta.repeat(2, 1))
    a, z = model(x)
    t = y[:, 0]
    event = (t > 0).float()
    late = (t >= 8).float()
    curve = y[:, 4:]
    bce = F.binary_cross_entropy_with_logits
    loss = 2.0 * bce(a[:, 0], event) + bce(a[:, 1], y[:, 1])
    # Estimar simultáneamente cuándo hay evidencia y cuánto avanza después.
    loss += bce(z[:, 0], (curve >= 0.90).float()) + 0.6 * bce(
        z[:, 1], (curve >= 0.80).float()
    )
    loss += F.smooth_l1_loss(z[:, 2], curve, beta=0.05)
    q = (curve[:, [30, 37]] - 0.90) * 20.0
    loss += F.smooth_l1_loss(a[:, 3:5], q.clamp(-2, 1.8), beta=0.2)
    loss += 0.6 * F.smooth_l1_loss(
        a[:, 5], ((curve[:, -1] - curve[:, -5]) * 25).clamp(-1.0, 2.0), beta=0.15
    )
    p, prob, mean, before = moments(a, model.bins)
    # Pérdida por masa y por distancia entre distribuciones ordenadas.
    label = ((t - 0.5) * 8).floor().long().clamp(0, 75)
    nll = F.cross_entropy(a[:, 6:], label, reduction="none")
    true = (model.bins[None] + 0.0625 > t[:, None]).float()
    crps = (p.cumsum(1) - true).square().sum(1) / 8
    dur = F.smooth_l1_loss(mean, t, beta=0.22, reduction="none")
    short = F.smooth_l1_loss(before, t, beta=0.19, reduction="none") * (1 - late)
    w = 1.0 + 0.5 * ((t - 8).abs() <= 0.5).float()
    loss += (
        event
        * w
        * (
            0.48 * nll
            + 0.9 * crps
            + dur
            + 0.7 * short
            + (prob - late).square()
            + bce(a[:, 2], late, reduction="none")
        )
    ).mean()
    if aug and model.arm >= 2:
        # Parejas con final común no obligan a inventar una diferencia.
        visible = (x[:half, -4:] - x[half:, -4:]).abs().mean((1, 2)) > 1e-4
        loss += (visible * F.relu(1.0 - a[:half, 0] + a[half:, 0])).mean()
        loss += 0.9 * (y[:, 1] * a[:, 0].sigmoid().square()).mean()
    return loss


def train(index, data, device, steps, batch, limit):
    arm = index // 4
    fold = index % 4
    torch.manual_seed(48900 + fold)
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
    weights = 1 + ((y[pos, 0] - 8).abs() <= 0.5).float() * 0.35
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
    opt = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.04)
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
