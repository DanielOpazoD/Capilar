"""Dinámica óptica local causal sobre siete por siete vecindades de la huella."""

import time
import torch
from torch import nn
from torch.nn import functional as F


def lag(x, n=1):
    return torch.cat([x[:, :1].expand(-1, n, *x.shape[2:]), x[:, :-n]], 1)


def derivatives(c, quality):
    """El campo normal aparente tiene unidades de celdas/s. No es flujo de sangre."""
    s = (c + lag(c) + lag(c, 2)) / 3
    dt = 2 / 15
    v = (s - lag(s, 2)) / dt
    a = (v - lag(v, 2)) / dt
    ok = torch.minimum(quality, lag(quality, 2))

    def grad(axis):
        ii = torch.arange(7, device=c.device)
        lo = (ii - 1).clamp_min(0)
        hi = (ii + 1).clamp_max(6)
        u = s.index_select(axis, hi) - s.index_select(axis, lo)
        den = (hi - lo).view(1, 1, 7, 1) if axis == 2 else (hi - lo).view(1, 1, 1, 7)
        return (
            u
            / den
            * torch.minimum(ok.index_select(axis, hi), ok.index_select(axis, lo))
        )

    gy, gx = grad(2), grad(3)
    alpha = -v / (gx.square() + gy.square() + 0.04)
    return (
        torch.stack(
            [v * 0.18, a * 0.025, gx, gy, alpha * gx * 0.12, alpha * gy * 0.12], -1
        )
        * ok[..., None]
    )


def features(x, arm, mix=None):
    # Permutar las curvas antes de calcular vecinos. Ninguna semilla de identidad en las variables.
    n, t = x.shape[:2]
    local = x[:, :, :441].view(n, t, 49, 9)
    aux = x[:, :, 441:]
    if arm == 0:
        local = local.mean(2, keepdim=True).expand_as(local)
    if arm == 1:
        if mix is None:
            raise ValueError("Falta permutación")
        local = local.gather(2, mix[:, None, :, None].expand_as(local))
    z = local.reshape(n, t, 7, 7, 9)
    b, g, r, qb, qg, qr, contact, bleach, w = z.unbind(-1)
    # Normalización por masa de la celda. B/G siguen disponibles con R recortado.
    red = qr / w.clamp_min(0.10)
    value = (r - red * g - (1 - red) * 0.5 * (b + g)) / w.clamp_min(0.15)
    reliability = torch.minimum(qb, qg)
    motion = (
        derivatives(value, reliability) if arm in [1, 3] else z.new_zeros(n, t, 7, 7, 6)
    )
    # La rama de promedios y la espacial tienen idéntica capacidad y número de pesos.
    field = torch.cat([z, value[..., None] * reliability[..., None], motion], -1)
    common = field.mean((2, 3))
    v = common - lag(common, 3)
    return (
        torch.cat([field.flatten(2), common, v, aux], -1).clamp(-5, 5) * aux[:, :, -1:]
    )


def permutation(n, seed, device):
    assert n % 9 == 0
    # Una permutación independiente por mano, compartida por sus 9 videos.
    g = torch.Generator().manual_seed(seed)
    return (
        torch.rand((n // 9, 49), generator=g)
        .argsort(1)
        .repeat_interleave(9, 0)
        .to(device)
    )


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.spatial = nn.Sequential(
            nn.Conv2d(16, 20, 3, padding=1),
            nn.SiLU(),
            nn.Conv2d(20, 20, 3, padding=1, stride=2),
            nn.SiLU(),
            nn.Flatten(),
            nn.Linear(320, 48),
            nn.SiLU(),
        )
        self.temporal = nn.Sequential(
            nn.Conv1d(90, 64, 4), nn.SiLU(), nn.Conv1d(64, 56, 3, dilation=2), nn.SiLU()
        )
        self.gru = nn.GRU(56, 64, batch_first=True)
        self.head = nn.Sequential(
            nn.Linear(64, 48), nn.SiLU(), nn.Dropout(0.18), nn.Linear(48, 6)
        )

    def forward(self, x):
        n, t = x.shape[:2]
        a = x[:, :, :784].reshape(n * t, 7, 7, 16).permute(0, 3, 1, 2)
        v = self.spatial(a).view(n, t, 48)
        temporal = torch.cat([v, x[:, :, 784:]], -1)
        h = self.temporal(F.pad(temporal.transpose(1, 2), (7, 0))).transpose(1, 2)
        y, _ = self.gru(h)
        return self.head(y)


def loss(model, x, y):
    p = model(x)
    valid = x[:, :, -1].clone()
    valid[:, :7] = 0
    event = y[:, 0:1].expand_as(valid)
    t = y[:, 1:2].expand_as(valid)
    level = y[:, 2:33]
    hit = y[:, 33:64]
    identity = y[:, 64:95]

    def ce(i, target):
        return F.binary_cross_entropy_with_logits(p[:, :, i], target, reduction="none")

    cost = 0.34 * ce(0, event) + ce(1, hit) + 0.38 * ce(4, identity)
    cost += (
        hit * 2.0 * F.smooth_l1_loss(p[:, :, 2] + 1.25, t, beta=0.17, reduction="none")
    )
    cost += event * 3 * (level - p[:, :, 3].sigmoid()).square()
    cost += (
        event
        * 0.38
        * F.smooth_l1_loss(
            p[:, :, 5],
            (1 - level).clamp_min(0.004).log() + 2.3,
            beta=0.5,
            reduction="none",
        )
    )
    # Antes del cruce no se pide a la red que adivine qué miembro va a detenerse.
    diff = p[::2, :, 1] - p[1::2, :, 1]
    rank = F.softplus(-diff) * hit[::2] * valid[1::2]
    cost += 0.65 * rank.repeat_interleave(2, 0)
    return (cost * valid).sum() / valid.sum().clamp_min(1)


def train(index, data, device, steps, batch, limit):
    start = time.monotonic()
    arm, fold = divmod(index, 4)
    torch.manual_seed(5500 + fold)
    model = Model().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=0.0014, weight_decay=0.015)
    x, y = data["entrena"]
    a, b = data["verifica"]
    x = features(x, arm, permutation(len(x), 45800 + fold, device))
    a = features(a, arm, permutation(len(a), 45900 + fold, device))
    ix = torch.arange(len(a), device=device).view(-1, 9)[:, :3].flatten()
    ab = torch.stack([ix, ix + 3], 1).flatten()
    a, b = a[ab], b[ab]
    best = float("inf")
    for step in range(1, steps + 1):
        pos = torch.randint(
            len(x) // 9, (batch // 2,), device=device
        ) * 9 + torch.randint(3, (batch // 2,), device=device)
        negative = torch.where(
            torch.rand(batch // 2, device=device) < 0.82, pos + 3, pos + 6
        )
        ix = torch.stack([pos, negative], 1).flatten()
        model.train()
        opt.zero_grad(set_to_none=True)
        cost = loss(model, x[ix], y[ix])
        cost.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if step % 40 == 0 or step == steps:
            model.eval()
            with torch.no_grad():
                score = float(loss(model, a, b))
            if score < best:
                best = score
                chosen = step
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
                }
            if step >= 120 and time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        arm=arm,
        fold=fold,
        steps=step,
        batch=batch,
        chosen=chosen,
        score=best,
    )
