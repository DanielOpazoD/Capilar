"""Aprender distorsión, ausencia de evidencia y tiempo a partir de una sola toma."""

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
        self.register_buffer("levels", torch.tensor([0.75, 0.85, 0.885, 0.90, 0.95]))
        self.register_buffer("grid", 0.5 + 0.25 * torch.arange(38))
        self.encoder = nn.Sequential(
            nn.Conv1d(124, 64, 3, padding=1),
            nn.SiLU(),
            nn.Dropout1d(0.1),
            nn.Conv1d(64, 48, 5, padding=4, dilation=2),
            nn.SiLU(),
            nn.Conv1d(48, 48, 5, padding=8, dilation=4),
            nn.SiLU(),
        )
        self.context = nn.Sequential(
            nn.Flatten(), nn.Linear(480, 96), nn.SiLU(), nn.Dropout(0.2)
        )
        self.states = nn.Sequential(
            nn.Conv1d(144, 48, 1), nn.SiLU(), nn.Conv1d(48, 6, 1)
        )
        self.head = nn.Sequential(
            nn.Linear(192, 96), nn.SiLU(), nn.Dropout(0.15), nn.Linear(96, 46)
        )

    def forward(self, x):
        h = self.encoder(((x - self.center) / self.scale).clamp(-5, 5).transpose(1, 2))
        g = self.context(F.avg_pool1d(h, 4, 4, ceil_mode=True))
        states = self.states(torch.cat((h, g[:, :, None].expand(-1, -1, 38)), 1))
        return self.head(torch.cat((g, h.mean(2), h[:, :, 22:].mean(2)), 1)), states


def objective(m, x, y, n=0):
    a, s = m(x)
    t = y[:, 1]
    hit = (t > 0).float()
    late = (t >= 8).float()
    yes = hit * (1 - late)
    ce = F.binary_cross_entropy_with_logits
    loss = (
        2 * ce(a[:, 0], hit)
        + ce(a[:, 1], y[:, 2])
        + (hit * ce(a[:, 2], late, reduction="none")).mean()
    )
    target = (y[:, None, 9:] >= m.levels[None, :, None] - 1e-6).float()
    loss += 2 * ce(s[:, :5], target) + ce(s[:, 3], target[:, 3])
    # Reloj de cifra condicionado a cruce antes de ocho. Distribución cubre ambos lados.
    bins = torch.softmax(-0.5 * ((m.grid[None, :] - t[:, None]) / 0.2) ** 2, 1)
    dist = F.cross_entropy(a[:, 8:], bins, reduction="none")
    clock = F.smooth_l1_loss(a[:, 3] + 6, t, reduction="none", beta=0.28)
    loss += ((1 + 0.4 * (t >= 6)) * (yes * clock + hit * dist)).mean()
    # Error absoluto del contraste en la cola respecto a su copia mejor conservada.
    err = torch.log1p(12 * y[:, 4].clamp_min(0))
    d = F.smooth_l1_loss(F.softplus(a[:, 4]), err, beta=0.3, reduction="none")
    loss += 2.5 * (d * (y[:, 4] >= 0) * (1 + (y[:, 0] >= 4).float())).mean()
    # Primer cambio observable retrasado más de medio segundo en el par contrafactual.
    loss += (
        1.2
        * ((y[:, 5] >= 0) * ce(a[:, 5], y[:, 5].clamp_min(0), reduction="none")).mean()
    )
    # El canal 7 estima semejanza de contrastes entre desenlaces incompatibles.
    known = y[:, 7] >= 0
    ambiguity = y[:, 7].clamp(0, 1)
    loss += 2.0 * (known * ce(a[:, 7], ambiguity, reduction="none")).mean()
    loss += 0.35 * ce(a[:, 6], y[:, 8])
    if m.arm in (2, 3):
        # Focalizar falsos finales y equilibrar el evento raro de borrado.
        loss += (
            1.3
            * ((y[:, 5] > 0) * ce(a[:, 5], torch.ones_like(t), reduction="none")).mean()
        )
        loss += 0.9 * (y[:, 2] * a[:, 0].sigmoid().square()).mean()
        if n:
            # Contraste entre las tomas completa y detenida. Sin margen obligatorio si son iguales.
            v = a[2 * n : 3 * n, 0]
            half = n // 2
            distance = 1 - ambiguity[2 * n : 2 * n + half]
            loss += 0.55 * (distance * F.softplus(1.0 - v[:half] + v[half:])).mean()
    if m.arm in (1, 3):
        # Reducción de ruido por predicción del contraste central del par más limpio.
        rec = F.smooth_l1_loss(
            s[:, 5], x[:, :, 6].clamp(-2, 2), reduction="none", beta=0.05
        )
        if n:
            ref = F.smooth_l1_loss(s[:n, 5], x[n : 2 * n, :, 6].clamp(-2, 2), beta=0.05)
            loss += 2 * ref
        loss += rec.mean()
    if m.arm in (2, 3):
        # Penalizar especialmente confundir detención y cruce con señal suficiente.
        loss += 0.8 * (y[:, 2] * ce(a[:, 0], hit, reduction="none")).mean()
        if n:
            delta = (a[:n, 0].sigmoid() - a[n : 2 * n, 0].detach().sigmoid()).abs()
            loss += 0.9 * (delta * torch.exp(-err[:n])).mean()
    return loss


def train(index, data, device, steps, batch, limit):
    fold = index % 4
    arm = index // 4
    torch.manual_seed(46401 + fold)

    def select(group):
        x, y = data[group]
        keep = (y[:, 0] != fold) & (y[:, 3] == 1)
        return x, y, keep

    x, y, keep = select("entrena")
    vx, vy, vkeep = select("verifica")
    vx, vy = vx[vkeep], vy[vkeep]
    valid = torch.where(keep)[0]
    paired = torch.where(keep & (y[:, 6] >= 0))[0]
    direct = torch.where(keep & (y[:, 0] >= 4) & (y[:, 7] >= 0) & (y[:, 1] > 0))[0]
    assert (
        keep[direct + 3].all()
        and (y[direct + 3, 2] == 1).all()
        and (y[direct + 3, 7] == y[direct, 7]).all()
    )
    assert keep[y[paired, 6].long()].all() and torch.all(
        y[paired, 1] == y[y[paired, 6].long(), 1]
    )
    assert batch % 8 == 0
    m = Model(arm).to(device)
    m.center.copy_(x[valid].mean((0, 1)))
    m.scale.copy_(x[valid].std((0, 1)).clamp_min(0.005))
    opt = torch.optim.AdamW(m.parameters(), lr=0.001, weight_decay=0.04)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.001, total_steps=steps, pct_start=0.12
    )
    n = batch // 4

    def draw(pool, k):
        return pool[torch.randint(len(pool), (k,), device=device)]

    trace = []
    start = time.monotonic()
    best = float("inf")
    for step in range(1, steps + 1):
        m.train()
        p = draw(paired, n)
        full = draw(direct, n // 2)
        ids = torch.cat((p, y[p, 6].long(), full, full + 3, draw(valid, n)))
        opt.zero_grad(set_to_none=True)
        loss = objective(m, x[ids], y[ids], n)
        loss.backward()
        nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        schedule.step()
        if step % 50 == 0 or step == steps:
            m.eval()
            with torch.no_grad():
                dev = objective(m, vx, vy).item()
            trace.append([step, loss.item(), dev])
            if dev < best:
                best = dev
                state = {
                    k: t.detach().cpu().numpy().copy()
                    for k, t in m.state_dict().items()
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
        training=len(valid),
        validation=len(vx),
    )
