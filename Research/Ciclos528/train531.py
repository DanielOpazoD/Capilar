"""Cuatro alternativas pareadas. Los hermanos RGB se usan únicamente como objetivos de ajuste."""

import time
import torch
from torch import nn
from torch.nn import functional as F


def features(x, relative):
    bgr = x[:, :, :39].reshape(*x.shape[:2], 13, 3).clamp_min(6).log()
    ch = torch.cat((bgr[..., :2] - bgr[..., 2:], bgr.mean(-1, keepdim=True)), -1)
    pulp = ch[:, :, :9]
    shaft = ch[:, :, 9:].mean(2, keepdim=True)
    z = pulp - shaft if relative else pulp
    delta = z - z[:, :3].mean(1, keepdim=True)
    return (
        torch.cat(
            ((delta * 27).flatten(2), z.std(2) * 15, delta.mean(2) * 35, x[:, :, 39:]),
            -1,
        ).clamp(-5, 5)
        * x[:, :, 43:]
    )


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.relative = bool(arm % 2)
        self.project = nn.Sequential(nn.Linear(38, 64), nn.LayerNorm(64), nn.SiLU())
        self.memory = nn.GRU(64, 64, 2, batch_first=True, dropout=0.15)
        self.head = nn.Sequential(
            nn.Linear(64, 40), nn.SiLU(), nn.Dropout(0.15), nn.Linear(40, 4)
        )
        self.restore = nn.Linear(64, 27)

    def forward(self, x):
        h, _ = self.memory(self.project(features(x, self.relative)))
        return self.head(h), self.restore(h)


def loss(m, x, y, target, arm):
    p, h = m(x)
    mask = x[:, :, 43]
    # Entrenamiento causal de todos los prefijos, sin etiqueta de cruce en una cola truncada.
    level = y[:, 3:]
    hit = (level >= 0.9 - 1e-6).float() * y[:, 1:2]
    active = y[:, 0:1].expand_as(hit)
    v = F.binary_cross_entropy_with_logits(p[:, :, 0], active, reduction="none")
    v = v * 0.35 + F.binary_cross_entropy_with_logits(p[:, :, 1], hit, reduction="none")
    v = v + hit * (1 + 0.35 * p[:, :, 2] - y[:, 2:3]).square() * 4
    v = v + active * 4 * (p[:, :, 3].sigmoid() - level).square()
    if arm >= 2:
        v = v + 0.55 * F.smooth_l1_loss(h, target, reduction="none").mean(-1)
    return (v * mask).sum() / mask.sum().clamp_min(1)


def train(index, data, device, steps, batch, limit):
    start = time.monotonic()
    arm, fold = divmod(index, 4)
    torch.manual_seed(5310 + fold)
    m = Model(arm).to(device)
    opt = torch.optim.AdamW(m.parameters(), lr=0.002, weight_decay=0.02)
    x, y = data["entrena"]
    a, b = data["verifica"]
    with torch.no_grad():
        clean = features(x[::3], True)[:, :, :27]
        val = features(a[::3], True)[:, :, :27].repeat_interleave(3, 0)
    best = float("inf")
    for step in range(1, steps + 1):
        m.train()
        ids = torch.randint(len(x), (batch,), device=device)
        opt.zero_grad(set_to_none=True)
        l = loss(m, x[ids], y[ids], clean[ids // 3], arm)
        l.backward()
        nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        if step % 40 == 0 or step == steps:
            m.eval()
            with torch.no_grad():
                score = float(loss(m, a, b, val, arm))
            if score < best:
                best = score
                chosen = step
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in m.state_dict().items()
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
