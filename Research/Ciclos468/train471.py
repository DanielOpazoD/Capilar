"""Separación óptica contrafactual y reloj ordinal con frontera explícita a ocho segundos."""

import time
import torch
from torch import nn
from torch.nn import functional as F


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.register_buffer("grid", torch.arange(1, 10.01, 0.25))
        self.register_buffer(
            "coords",
            torch.tensor(
                [[x, y] for y in range(-2, 3) for x in range(-2, 3)],
                dtype=torch.float32,
            ),
        )
        self.project = nn.Sequential(
            nn.Linear(124, 80), nn.SiLU(), nn.Dropout(0.15), nn.Linear(80, 64)
        )
        self.encoder = nn.Sequential(
            nn.Conv1d(64, 64, 3, padding=1),
            nn.SiLU(),
            nn.Dropout1d(0.12),
            nn.Conv1d(64, 64, 5, padding=4, dilation=2),
            nn.SiLU(),
            nn.Conv1d(64, 48, 3, padding=4, dilation=4),
            nn.SiLU(),
        )
        self.temporal = nn.Conv1d(48, 3, 1)
        self.head = nn.Sequential(
            nn.Linear(48 * 6, 96), nn.SiLU(), nn.Dropout(0.2), nn.Linear(96, 42)
        )

    def forward(self, x):
        # Conservar el exceso de cromaticidad local respecto a testigos proximales.
        a = x[:, :, :116].reshape(-1, 19, 29, 4)
        b = a[:, :, :, :3]
        mask = a[:, :, :, 3:]
        ref = b[:, :, 25:].sum(2, keepdim=True) / mask[:, :, 25:].sum(
            2, keepdim=True
        ).clamp_min(1)
        d = (b - ref * mask) * 10
        z = 0.75 * d[..., 1] + 0.25 * d[..., 0] - d[..., 2]
        light = d.mean(-1)
        feat = torch.stack((z, light, d[..., 0] - d[..., 1], mask[..., 0]), -1).clamp(
            -5, 5
        )
        s = self.project(torch.cat((feat.flatten(2), x[:, :, 116:].clamp(-3, 3)), 2))
        h = self.encoder(s.transpose(1, 2))
        pool = torch.cat(
            (F.avg_pool1d(h, 4, 4, ceil_mode=True).flatten(1), h[:, :, 13:17].mean(-1)),
            1,
        )
        return self.head(pool), self.temporal(h)


def perturb(model, x):
    # Superponer cambios ópticos suaves en coordenadas del tejido sin modificar la perfusión.
    b = len(x)
    rand = torch.rand(b, 10, device=x.device)
    loc = (rand[:, None, :2] - 0.5) * 5
    distance = (model.coords[None] - loc).square().sum(-1)
    footprint = torch.exp(-distance / (0.6 + rand[:, 2:3] * 5))
    footprint = torch.cat((footprint, torch.zeros_like(footprint[:, :4])), 1)
    t = torch.arange(19, device=x.device)[None, :]
    sweep = ((t - 3 - rand[:, 3:4] * 12) / (1 + rand[:, 4:5] * 3)).sigmoid()
    path = torch.where(rand[:, 5:6] > 0.5, sweep, 4 * sweep * (1 - sweep))
    chrom = (rand[:, 6:9] - 0.5) * 0.075 + (rand[:, 9:] - 0.5) * 0.12
    delta = (
        path[:, :, None, None] * footprint[:, None, :, None] * chrom[:, None, None, :]
    )
    y = x.clone()
    z = y[:, :, :116].reshape(b, 19, 29, 4)
    z[:, :, :, :3] += delta * z[:, :, :, 3:]
    y[:, :, :116] = z.flatten(2)
    return y


def objective(model, x, y, aug=False):
    n = len(x)
    if aug and model.arm in (1, 3):
        half = n // 2
        # Dos observaciones del mismo episodio, con luz común o localizada.
        x = torch.cat((x[:half], perturb(model, x[:half])))
        y = torch.cat((y[:half], y[:half]))
    a, z = model(x)
    t = y[:, 0]
    event = (t > 0).float()
    late = (t >= 8).float()
    curve = y[:, 4:]
    bce = F.binary_cross_entropy_with_logits
    loss = 2 * bce(a[:, 0], event) + bce(a[:, 1], y[:, 1])
    loss += bce(z[:, 0], (curve >= 0.90 - 1e-6).float()) + F.smooth_l1_loss(
        z[:, 1], curve, beta=0.06
    )
    loss += bce(z[:, 2], (curve >= 0.80 - 1e-6).float())
    # La clase prolongada se aprende solo en recuperaciones que realmente cruzan.
    cost = bce(a[:, 2], late, reduction="none")
    timing = F.smooth_l1_loss(a[:, 3] + 6, t, beta=0.3, reduction="none")
    target = torch.softmax(-0.5 * ((model.grid[None] - t[:, None]) / 0.25).square(), 1)
    dist = F.cross_entropy(a[:, 5:], target, reduction="none")
    loss += (event * (2 * cost + timing + dist)).mean()
    if model.arm in (2, 3):
        near = event * (t >= 6)
        loss += (near * (2 * cost + timing)).mean()
        # Fracción reconstruida al segundo ocho, índice 15 con origen a 0,5 s.
        loss += 1.5 * F.smooth_l1_loss(a[:, 4], (curve[:, 15] - 0.9) * 10, beta=0.25)
        loss += 0.7 * (y[:, 1] * a[:, 0].sigmoid().square()).mean()
    if aug and model.arm in (1, 3):
        p = a[:, [0, 1, 2]].sigmoid()
        loss += 1.5 * F.mse_loss(p[:half], p[half:]) + F.smooth_l1_loss(
            z[:half, 1], z[half:, 1], beta=0.05
        )
    return loss


def train(index, data, device, steps, batch, limit):
    fold = index % 4
    arm = index // 4
    torch.manual_seed(47100 + fold)
    x, y = data["entrena"]
    keep = (y[:, 2] > 0) & (y[:, 3] != fold)
    vx, vy = data["verifica"]
    ok = vy[:, 2] > 0
    vx, vy = vx[ok], vy[ok]
    weights = keep.float() * (1.0 + (y[:, 0] > 0).float() + 0.5 * (y[:, 1] > 0).float())
    choices = torch.multinomial(weights, batch * steps, replacement=True).reshape(
        steps, batch
    )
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
