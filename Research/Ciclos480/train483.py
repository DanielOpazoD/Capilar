"""Discriminar un cruce del límite de tiempo con dos escalas de observación."""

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
        self.register_buffer("cuts", torch.linspace(7.0, 9.0, 17))
        self.temporal = nn.Sequential(
            nn.Conv1d(124, 64, 3, padding=1),
            nn.SiLU(),
            nn.Dropout1d(0.12),
            nn.Conv1d(64, 64, 4, 2, padding=1),
            nn.SiLU(),
        )
        self.local = nn.Sequential(
            nn.Linear(124, 64), nn.SiLU(), nn.Dropout(0.15), nn.Linear(64, 32)
        )
        self.encoder = nn.Sequential(
            nn.Conv1d(96, 80, 3, padding=1),
            nn.SiLU(),
            nn.Dropout1d(0.12),
            nn.Conv1d(80, 64, 5, dilation=2, padding=4),
            nn.SiLU(),
            nn.Conv1d(64, 64, 3, dilation=3, padding=3),
            nn.SiLU(),
        )
        self.curve = nn.Conv1d(64, 6, 1)
        self.head = nn.Sequential(
            nn.Linear(64 * 7, 128), nn.SiLU(), nn.Dropout(0.20), nn.Linear(128, 6 + 17)
        )

    def forward(self, x):
        t = x[:, :, :248].reshape(-1, 38, 124)
        signal = self.temporal(
            ((t - self.center) / self.scale).clamp(-5, 5).transpose(1, 2)
        )
        p = x[:, :, 248:]
        a = p[:, :, :116].reshape(-1, 19, 29, 4)
        b = a[:, :, :, :3]
        mask = a[:, :, :, 3:]
        ref = b[:, :, 25:].sum(2, keepdim=True) / mask[:, :, 25:].sum(
            2, keepdim=True
        ).clamp_min(1)
        d = ((b - ref * mask) * 12).clamp(-6, 6)
        color = 0.75 * d[..., 1] + 0.25 * d[..., 0] - d[..., 2]
        vel = F.pad(color[:, 1:] - color[:, :-1], (0, 0, 1, 0))
        patch = torch.stack((color, vel, d.mean(-1), mask[..., 0]), -1).flatten(2)
        local = self.local(torch.cat((patch, p[:, :, 116:].clamp(-3, 3)), 2)).transpose(
            1, 2
        )
        if self.arm == 0:
            local = torch.zeros_like(local)
        h = self.encoder(torch.cat((signal, local), 1))
        # Antes del límite, entorno de 8 s y extremo final se mantienen separados.
        pool = torch.cat(
            (
                F.avg_pool1d(h, 5, 5, ceil_mode=True).flatten(1),
                h[:, :, 12:15].mean(-1),
                h[:, :, 15:17].mean(-1),
                h[:, :, 17:].mean(-1),
            ),
            1,
        )
        return self.head(pool), self.curve(h).reshape(-1, 3, 2, 19).transpose(
            2, 3
        ).reshape(-1, 3, 38)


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
        delta = torch.rand(half, 1, device=x.device) * 1.2 - 0.6
        delta = torch.where(torch.rand_like(delta) < 0.5, 0.0, delta)
        x, y = shift(x, y, delta.repeat(2, 1))
    a, z = model(x)
    t = y[:, 0]
    curve = y[:, 4:]
    event = (t > 0).float()
    late = (t >= 8).float()
    bce = F.binary_cross_entropy_with_logits
    loss = 2 * bce(a[:, 0], event) + bce(a[:, 1], y[:, 1])
    loss += bce(z[:, 0], (curve >= 0.90).float()) + 0.5 * bce(
        z[:, 1], (curve >= 0.80).float()
    )
    loss += F.smooth_l1_loss(z[:, 2], curve, beta=0.08)
    # La banda ordinal solo tiene sentido entre episodios que sí cruzan.
    labels = (t[:, None] >= model.cuts).float()
    ordinal = bce(a[:, 6:], labels, reduction="none").mean(-1)
    err = F.smooth_l1_loss(a[:, 3] + 8, t, beta=0.3, reduction="none")
    boundary = bce(a[:, 2], late, reduction="none")
    w = 1.0 + ((t - 8).abs() <= 0.5).float() * (1.0 if model.arm >= 2 else 0.0)
    loss += (event * (w * (1.7 * boundary + ordinal) + err)).mean()
    # Contraste residual a 8 s y al final, incluidos controles.
    loss += F.smooth_l1_loss(
        a[:, 4:6], ((curve[:, [30, 37]] - 0.90) * 20).clamp(-2, 1.8), beta=0.2
    )
    if aug and model.arm >= 2:
        # Los pares indistinguibles no reciben penalización de orden.
        visible = (x[:half, -4:] - x[half:, -4:]).abs().mean((1, 2)) > 1e-4
        loss += (visible * F.relu(1.0 - a[:half, 0] + a[half:, 0])).mean()
        loss += 0.7 * (y[:, 1] * a[:, 0].sigmoid().square()).mean()
        loss += 0.3 * F.relu(a[:, 7:] - a[:, 6:-1]).mean()
    return loss


def train(index, data, device, steps, batch, limit):
    arm = index // 4
    fold = index % 4
    torch.manual_seed(48300 + fold)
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
    weights = 1 + ((y[pos, 0] - 8).abs() <= 0.5).float() * 0.8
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
