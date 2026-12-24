"""Detector de recuperación y duración condicional. Redes con y sin supervisión regional y dilatación."""

import time
import torch
from torch import nn
from torch.nn import functional as F


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.local = nn.Sequential(
            nn.Linear(116, 96), nn.SiLU(), nn.Dropout(0.12), nn.Linear(96, 64)
        )
        self.encoder = nn.Sequential(
            nn.Conv1d(72, 80, 3, padding=1),
            nn.SiLU(),
            nn.Dropout1d(0.14),
            nn.Conv1d(80, 80, 5, dilation=2, padding=4),
            nn.SiLU(),
            nn.Conv1d(80, 64, 3, dilation=3, padding=3),
            nn.SiLU(),
        )
        self.tail = nn.Conv1d(64, 3, 1)
        self.damage = nn.Linear(64, 25)
        self.head = nn.Sequential(
            nn.Linear(64 * 6, 96), nn.SiLU(), nn.Dropout(0.2), nn.Linear(96, 6)
        )

    def forward(self, x):
        a = x[:, :, :116].reshape(-1, 19, 29, 4)
        b = a[:, :, :, :3]
        mask = a[:, :, :, 3:]
        ref = b[:, :, 25:].sum(2, keepdim=True) / mask[:, :, 25:].sum(
            2, keepdim=True
        ).clamp_min(1)
        d = ((b - ref * mask) * 12).clamp(-6, 6)
        color = 0.75 * d[..., 1] + 0.25 * d[..., 0] - d[..., 2]
        vel = F.pad(color[:, 1:] - color[:, :-1], (0, 0, 1, 0))
        feat = torch.stack((color, vel, d.mean(-1), mask[..., 0]), -1).flatten(2)
        h = self.encoder(
            torch.cat((self.local(feat), x[:, :, 116:].clamp(-3, 3)), 2).transpose(1, 2)
        )
        lossmap = self.damage(h[:, :, -8:].mean(2))
        local = self.tail(h)
        # Leer por separado el centro de la ventana de 8 s y la cola final.
        pool = torch.cat(
            (
                F.avg_pool1d(h, 5, 5, ceil_mode=True).flatten(1),
                h[:, :, 14:17].mean(-1),
                h[:, :, -2:].mean(-1),
            ),
            1,
        )
        return self.head(pool), local, lossmap


def slow(x, y):
    # Misma transformación de coordenadas temporales para el control y su recuperación.
    n = len(x)
    rates = 1 + 0.30 * torch.rand(n // 2, 1, device=x.device)
    rates = torch.where(torch.rand_like(rates) < 0.5, 1.0, rates).repeat(2, 1)
    u = (torch.arange(1, 20, device=x.device)[None] / rates - 1).clamp(0, 18)
    j = u.long()
    ii = torch.arange(n, device=x.device)[:, None]
    z = torch.cat((x, y[:, 4:23, None]), 2)
    a = z[ii, j]
    z = a + (z[ii, (j + 1).clamp(max=18)] - a) * (u - j).unsqueeze(-1)
    label = y.clone()
    label[:, 4:23] = z[:, :, -1]
    label[:, 0] *= rates[:, 0]
    return z[:, :, :-1], label


def objective(model, x, y, aug=False):
    if aug and model.arm in (2, 3):
        x, y = slow(x, y)
    a, z, lossmap = model(x)
    t = y[:, 0]
    event = (t > 0).float()
    observed = event * (t <= 9.5).float()
    late = (t >= 8).float()
    curve = y[:, 4:23]
    bce = F.binary_cross_entropy_with_logits
    loss = (
        2 * bce(a[:, 0], observed)
        + bce(a[:, 1], y[:, 1])
        + bce(a[:, 5], (t > 9.5).float())
    )
    # La duración tardía no certifica que exista un cruce.
    loss += (
        event
        * (
            2 * bce(a[:, 2], late, reduction="none")
            + F.smooth_l1_loss(a[:, 3] + 7, t, beta=0.25, reduction="none")
        )
    ).mean()
    loss += bce(z[:, 0], (curve >= 0.9).float()) + F.smooth_l1_loss(
        z[:, 1], curve, beta=0.05
    )
    loss += bce(z[:, 2], (curve >= 0.8).float()) * 0.5
    loss += F.smooth_l1_loss(
        a[:, 4], ((curve[:, 15] - 0.9) * 10).clamp(-2, 1), beta=0.2
    )
    damage = y[:, 23:]
    valid = (damage >= 0).float()
    loss += ((lossmap.sigmoid() - damage).abs() * valid).sum() / valid.sum().clamp_min(
        1
    )
    if aug and model.arm in (1, 3):
        half = len(x) // 2
        # Solo pares observados, sin premiar un orden cuando no hay diferencia óptica.
        margin = F.relu(0.8 - a[:half, 0] + a[half:, 0])
        visible = (x[:half, -4:, :100] - x[half:, -4:, :100]).abs().mean((1, 2)) > 0.001
        loss += (margin * observed[:half] * visible).mean()
        loss += 0.8 * (a[:, 0].sigmoid().square() * y[:, 1]).mean()
    return loss


def train(index, data, device, steps, batch, limit):
    arm = index // 4
    fold = index % 4
    torch.manual_seed(47700 + fold)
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
    weights = 1 + (y[pos, 0] >= 7).float() * 0.6
    sel = pos[torch.multinomial(weights, batch * steps // 2, replacement=True)].reshape(
        steps, -1
    )
    controls = sel + 3 + 3 * (torch.rand_like(sel.float()) < 0.28).long()
    choices = torch.cat((sel, controls), 1)
    vx, vy = data["verifica"]
    ok = vy[:, 2] > 0
    vx, vy = vx[ok], vy[ok]
    model = Model(arm).to(device)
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
