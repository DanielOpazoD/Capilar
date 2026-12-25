"""Cuatro ablaciones causales con igual capacidad. El tiempo del último cuadro no es una entrada."""

import time

import torch
from torch import nn
from torch.nn import functional as F

N = 67
F0 = 93
L = 288
CHANNELS = 93 + 3 * (9 * 2 + 4) + 4


def timeline(device):
    return (
        torch.cat(
            [
                torch.arange(12, 67, 2, device=device),
                torch.arange(72, 301, 6, device=device),
            ]
        ).float()
        / 30
    )


def features(x):
    assert x.shape[1:] == (N, F0)
    a = x[:, :, :81].view(len(x), N, 9, 9)
    w = a[:, :, :, 5]
    change = a[:, :, :, 3]
    color = a[:, :, :, :3]
    avg = (color * w[..., None]).sum(2) / w.sum(2, keepdim=True).clamp_min(0.1)
    c = (change * w).sum(2) / w.sum(2).clamp_min(0.1)
    pooled = torch.cat([avg, c.unsqueeze(-1)], -1)
    t = timeline(x.device)
    pts = [x, pooled]
    for lag in [0.14, 0.40, 0.80]:
        j = (torch.searchsorted(t, t - lag + 0.025, right=True) - 1).clamp_min(0)
        q = torch.minimum(w, w[:, j])
        dx = (change - change[:, j]) * q
        dg = (color[:, :, :, 1] - color[:, j, :, 1]) * q
        dt = (t - t[j]).clamp_min(0.10)[None, :, None]
        pts.extend([dx, dg, (pooled - pooled[:, j]) * (lag / dt)])
    return torch.cat(pts, -1).clamp(-6, 6) * x[:, :, -1:]


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.frame = nn.Sequential(
            nn.Linear(CHANNELS, 104), nn.SiLU(), nn.Linear(104, 80), nn.SiLU()
        )
        self.time = nn.Sequential(
            nn.Conv1d(80, 80, 4), nn.SiLU(), nn.Conv1d(80, 64, 3, dilation=2), nn.SiLU()
        )
        self.memory = nn.GRU(64, 80, batch_first=True)
        self.head = nn.Sequential(
            nn.Linear(80, 64), nn.SiLU(), nn.Dropout(0.14), nn.Linear(64, 16)
        )

    def forward(self, z):
        f = self.frame(z).transpose(1, 2)
        h = self.time(F.pad(f, (7, 0))).transpose(1, 2)
        v, _ = self.memory(h)
        return self.head(v)


def cost(p, x, y, arm):
    t = timeline(p.device)[None, :]
    mask = x[:, :, 92] * ((t >= 0.79) & (t < 8.01))
    event = y[:, 0:1].expand_as(mask)
    true_time = y[:, 1:2].clamp_min(0.1)
    level = y[:, 2:69]
    hit = y[:, 69:136]

    def ce(vals, target):
        return F.binary_cross_entropy_with_logits(vals, target, reduction="none")

    def huber(vals, target, beta=0.25):
        return F.smooth_l1_loss(
            vals, target.expand_as(vals), beta=beta, reduction="none"
        )

    # Escala logarítmica de tiempo. El error en segundos también interviene en la selección.
    clock = p[:, :, 2]
    dc = huber(clock, true_time.log(), 0.11)
    fraction = p[:, :, 3].sigmoid()
    value = (
        ce(p[:, :, 1], hit)
        + 0.32 * ce(p[:, :, 0], event)
        + hit * dc * 2.3
        + event * 3.0 * (level - fraction).square()
    )
    if arm >= 1:
        # Cambio a +400 ms y color terminal por sector sobre la misma referencia fija.
        final = y[:, None, 136:145]
        support = y[:, None, 145:154]
        value = value + 0.32 * (huber(p[:, :, 7:], final, 0.18) * support).sum(
            -1
        ) / support.sum(-1).clamp_min(1)
        value = value + 0.60 * huber(p[:, :, 4], y[:, 154:221], 0.11) * y[:, 221:288]
        # Estabilidad y T90 son preguntas distintas: el control interrumpido también puede estabilizarse.
        steady = ((level[:, -1:] - level) <= 0.02).float()
        value = value + 0.25 * event * ce(p[:, :, 5], steady)
    if arm >= 2:
        residual = ((1 - level).clamp_min(0.005) / 0.1).log()
        value = value + 0.17 * event * huber(p[:, :, 6], residual, 0.4)
        # El prior penaliza retrocesos, no impone un cambio mínimo. Admite una pausa.
        back = F.relu(fraction[:, :-1] - fraction[:, 1:] - 0.005)
        value = value + event * 1.8 * F.pad(back, (1, 0))
    if arm == 3:
        # Solo comparar un gemelo con otro cuando el cruce ya se produjo.
        gap = p[::2, :, 1] - p[1::2, :, 1]
        pair = F.softplus(-gap) * hit[::2] * mask[1::2]
        value = value + 0.80 * pair.repeat_interleave(2, 0)
    # Por video, para que las colas más largas no dominen.
    weight = mask * (1 + (t <= 2.21) * 0.65)
    return ((value * weight).sum(1) / weight.sum(1).clamp_min(1)).mean()


def train(index, data, device, steps, batch, limit):
    start = time.monotonic()
    arm, fold = divmod(index, 4)
    torch.manual_seed(55600 + fold)
    model = Model().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=0.00165, weight_decay=0.012)
    x, y = data["entrena"]
    a, b = data["verifica"]
    assert x.shape[0] % 9 == 0 and a.shape[0] % 9 == 0 and y.shape[1] == b.shape[1] == L
    x, a = features(x), features(a)
    assert x.shape[-1] == CHANNELS
    best = float("inf")
    for step in range(1, steps + 1):
        pos = torch.randint(
            len(x) // 9, (batch // 2,), device=device
        ) * 9 + torch.randint(3, (batch // 2,), device=device)
        neg = torch.where(
            torch.rand(batch // 2, device=device) < 0.84, pos + 3, pos + 6
        )
        i = torch.stack([pos, neg], 1).flatten()
        model.train()
        opt.zero_grad(set_to_none=True)
        loss = cost(model(x[i]), x[i], y[i], arm)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if step % 50 == 0 or step == steps:
            model.eval()
            with torch.no_grad():
                # Todas las variantes eligen época con el mismo criterio independiente de auxiliares.
                score = float(cost(model(a), a, b, 0))
            if score < best:
                best = score
                chosen = step
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
                }
            if step >= 150 and time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        arm=arm,
        fold=fold,
        batch=batch,
        steps=step,
        best=best,
        chosen=chosen,
    )
