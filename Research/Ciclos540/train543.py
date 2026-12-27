"""Convolución temporal causal y GRU. Comparación pareada de óptica y supervisión."""

import time
import torch
from torch import nn
from torch.nn import functional as F


def smooth(z, n):
    a = F.pad(z.transpose(1, 2), (n - 1, 0), mode="replicate")
    return F.avg_pool1d(a, n, 1).transpose(1, 2)


def features(x, fixed):
    valid = (x[:, :, 140:141] > 0).float()
    rgb = x[:, :, :99].reshape(*x.shape[:2], 33, 3).clamp_min(8).log()
    if fixed:
        rgb = torch.cat(
            [rgb[:, :, :, :2], x[:, :, 147:180, None].clamp_min(8).log()], 3
        )
    # El verde y azul conservan información propia incluso cuando R llega al techo.
    ch = torch.cat(
        (
            rgb[..., 0:1] - rgb[..., 1:2],
            rgb[..., 1:2] - rgb[..., 2:],
            rgb.mean(-1, keepdim=True),
        ),
        -1,
    )
    observed = x[:, :, 99:132, None]
    if fixed:
        # Fijar la ponderación al finalizar el anclaje, sin mirar el resto del video.
        weights = (0.25 + 0.75 * observed[:, 7:13].mean(1, keepdim=True)).expand_as(
            observed
        )
    else:
        weights = observed

    def avg(a, b):
        w = weights[:, :, a:b].square()
        return (ch[:, :, a:b] * w).sum(2) / w.sum(2).clamp_min(0.1)

    ref = avg(25, 33)
    key = avg(0, 25) - ref
    parts = torch.cat([avg(i, i + 5) - ref for i in range(0, 25, 5)], 2)
    # Escalas de 0,1, 0,3 y 0,8 segundos. Ninguna ventana lee el futuro.
    z = smooth(key, 3)
    v = torch.cat([(z - smooth(key, n)) * 75 for n in (6, 12, 24)], 2)
    a = torch.cat(
        [
            v,
            (z - z[:, :1]) * 13,
            (parts - smooth(parts, 12)) * 35,
            (ref - smooth(ref, 9)) * 40,
            x[:, :, 132:137],
            observed[:, :, :25, 0].mean(2, keepdim=True),
            x[:, :, 141:147],
            valid,
        ],
        2,
    )
    return a.clamp(-5, 5) * valid


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.front = nn.Sequential(
            nn.Conv1d(43, 64, 5), nn.SiLU(), nn.Conv1d(64, 56, 3, dilation=3), nn.SiLU()
        )
        self.gru = nn.GRU(56, 64, batch_first=True)
        self.head = nn.Sequential(
            nn.Linear(64, 48), nn.SiLU(), nn.Dropout(0.18), nn.Linear(48, 7)
        )

    def forward(self, x):
        a = self.front(F.pad(x.transpose(1, 2), (10, 0))).transpose(1, 2)
        z, _ = self.gru(a)
        return self.head(z)


def loss(model, x, y, aux):
    z = model(x)
    valid = x[:, :, -1]
    event = y[:, :1].expand_as(valid)
    t = y[:, 1:2]
    level = y[:, 2:146]
    identity = y[:, 146:]
    valid = valid.clone()
    valid[:, :13] = 0
    hit = ((level >= 0.90 - 1e-6) & (t > 0)).float()
    bce = F.binary_cross_entropy_with_logits
    cost = 0.28 * bce(z[:, :, 0], event, reduction="none") + bce(
        z[:, :, 1], hit, reduction="none"
    )
    cost = cost + hit * F.smooth_l1_loss(
        z[:, :, 2] + 1.25, t.expand_as(hit), reduction="none", beta=0.20
    )
    cost = cost + event * (level - z[:, :, 3].sigmoid()).square() * 3
    if aux:
        cost = cost + 0.65 * bce(z[:, :, 6], identity, reduction="none")
        ahead = F.pad(level[:, 6:], (0, 6))
        cost = cost + 0.7 * event * (z[:, :, 4] - (ahead - level) * 15).abs() * F.pad(
            valid[:, 6:], (0, 6)
        )
        cost = cost + 0.4 * event * F.smooth_l1_loss(
            z[:, :, 5], (1 - level).clamp_min(0.003).log() + 2.3, reduction="none"
        )
        # La pareja detenida tiene la misma escena. Se compara después del cruce.
        d = z[::2, :, 1] - z[1::2, :, 1]
        ranking = F.softplus(-d) * hit[::2] * valid[1::2]
        cost = cost + 0.45 * ranking.repeat_interleave(2, 0)
    return (cost * valid).sum() / valid.sum().clamp_min(1)


def train(index, data, device, steps, batch, limit):
    started = time.monotonic()
    arm, fold = divmod(index, 4)
    torch.manual_seed(5430 + fold)
    model = Model().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=0.0016, weight_decay=0.012)
    x, y = data["entrena"]
    a, b = data["verifica"]
    x = features(x, arm % 2)
    ids = torch.arange(len(a), device=device).view(-1, 9)[:, :3].flatten()
    val = torch.stack([ids, ids + 3], 1).flatten()
    a = features(a[val], arm % 2)
    b = b[val]
    best = float("inf")
    for step in range(1, steps + 1):
        pairs = torch.randint(
            len(x) // 9, (batch // 2,), device=device
        ) * 9 + torch.randint(3, (batch // 2,), device=device)
        neg = torch.where(
            torch.rand(batch // 2, device=device) < 0.75, pairs + 3, pairs + 6
        )
        ids = torch.stack([pairs, neg], 1).flatten()
        model.train()
        opt.zero_grad(set_to_none=True)
        v = loss(model, x[ids], y[ids], arm >= 2)
        v.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if step % 40 == 0 or step == steps:
            model.eval()
            with torch.no_grad():
                score = float(loss(model, a, b, arm >= 2))
            if score < best:
                best = score
                chosen = step
                state = {
                    k: p.detach().cpu().numpy().copy()
                    for k, p in model.state_dict().items()
                }
            if step >= 120 and time.monotonic() - started > limit:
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
