"""Estimación retrospectiva del déficit y del cruce con perturbaciones emparejadas."""

import time

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn


def geometry():
    angle = torch.arange(8) * (torch.pi / 4)
    ring = torch.stack([torch.cos(angle), torch.sin(angle)], 1)
    return torch.cat([torch.zeros(1, 2), ring[::2] * 0.78, ring * 1.49])


def components(x):
    return x[:, :, :14].reshape(-1, 38, 2, 7), x[:, :, 14:66].reshape(-1, 38, 13, 4)


def augment(x, points, u, weak, local):
    """Misma perturbación en los dos integrantes de cada pareja de desarrollo."""
    ref, p = components(x)
    rgb = p[..., :3]
    dark = ref[..., :3].mean(2, keepdim=True)
    if weak:
        c = rgb - dark
        gain = torch.where(u[:, 0] < 0.6, 0.35 + 0.6 * u[:, 1], 1.0)[
            :, None, None, None
        ]
        rgb = rgb + (gain - 1) * (c - c.mean(-1, keepdim=True))
    if local:
        axis = torch.linspace(0, 1, 38, device=x.device)[None, :, None, None]
        v = u[:, None, None]
        center = 3 * (v[..., 2:4] - 0.5) + (axis - 0.5) * (v[..., 4:6] - 0.5) * 3
        radius = 0.55 + v[..., 6:7] * 3
        z = torch.exp(
            -0.5 * ((points - center) / radius).square().sum(-1, keepdim=True)
        )
        wave = torch.sigmoid((axis - v[..., 7:8]) / (0.04 + 0.16 * v[..., 8:9]))
        profile = torch.where(v[..., 9:10] < 0.4, wave * 4 * (1 - wave), wave)
        power = (v[..., 10:11] - 0.5) * 0.85
        tint = torch.cat(
            [
                power,
                -power * (0.5 + v[..., 11:12]),
                0.4 * power * (v[..., 12:13] - 0.5),
            ],
            -1,
        )
        field = profile * tint
        rgb = rgb + field * z
        # El halo y la falange pueden recibir una fracción diferente del cambio.
        rim = z[:, :, 5:].mean(2, keepdim=True)
        light = torch.cat([rim * (0.45 + 0.7 * v[..., 13:14]), rim * v[..., 14:15]], 2)
        ref = torch.cat([ref[..., :3] + light * field, ref[..., 3:]], -1)
    out = torch.cat([rgb, p[..., 3:]], -1)
    return torch.cat([ref.flatten(2), out.flatten(2), x[:, :, 66:]], 2).clamp(-8, 8)


def features(x):
    ref, p = components(x)
    # Descomponer la variación frente a los dos testigos y comparar con la huella inicial.
    green = p[..., 1] - p[..., 0]
    c = green[:, :, :, None] - (ref[..., 1] - ref[..., 0])[:, :, None, :]
    weights = 0.1 + p[..., 3:4].clamp(0, 1)
    early = c[:, :3].mean(1, keepdim=True)
    amp = early.square().mean(2, keepdim=True).add(0.04).sqrt()
    projection = (weights * c * early).sum(2) / (weights * early.square()).sum(
        2
    ).clamp_min(0.12)
    matched = (
        (c - c.mean(2, keepdim=True)) * (early - early.mean(2, keepdim=True))
    ).mean(2)
    normalized = c / amp
    return torch.cat(
        [
            x,
            normalized.flatten(2),
            projection,
            matched,
            normalized[:, :, :5].mean(2) - normalized[:, :, 5:].mean(2),
        ],
        2,
    ).clamp(-6, 6)


class Block(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.conv = nn.Conv1d(
            64, 128, 3, padding=d, dilation=d, padding_mode="replicate"
        )
        self.norm = nn.GroupNorm(8, 64)

    def forward(self, x):
        return x + F.glu(self.conv(self.norm(x)), dim=1)


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer("points", geometry())
        self.encoder = nn.Sequential(
            nn.Conv1d(124, 64, 1), *[Block(d) for d in (1, 2, 4, 8, 1)]
        )
        self.curve = nn.Conv1d(64, 2, 1)
        self.clock = nn.Conv1d(64, 1, 1)
        self.no = nn.Sequential(nn.Linear(192, 64), nn.SiLU(), nn.Linear(64, 1))

    def forward(self, x):
        h = self.encoder(features(x).transpose(1, 2))
        center, scale = self.curve(h).unbind(1)
        mean = 0.1 + 0.12 * center
        sigma = 0.012 + 0.04 * F.softplus(scale)
        pooled = torch.cat([h.mean(2), h[:, :, -6:].mean(2), h[:, :, :3].mean(2)], 1)
        logits = torch.cat([self.clock(h).squeeze(1), self.no(pooled)], 1)
        return logits, mean, sigma


def score(pred, y):
    logits, mean, sigma = pred
    axis = torch.arange(38, device=y.device) * 0.25 + 0.50
    truth = (y[:, 0:1] > 0) & (axis >= y[:, 1:2])
    idx = 38 - truth.sum(1)
    p = logits.softmax(1)[:, :38].cumsum(1)
    err = (p - truth.float()).square()
    nll = 0.5 * ((mean - y[:, 6:44]) / sigma).square() + sigma.log()
    val = (nll.mean(1) * y[:, 5]).sum() / y[:, 5].sum().clamp_min(1)
    return (
        F.cross_entropy(logits, idx)
        + 4 * err.mean()
        + 2 * err[:, -1].mean()
        + 0.45 * val
    )


def train(index, data, device, steps=3200, batch=96, limit=200.0):
    start = time.monotonic()
    seed = 294040 + index % 2
    torch.manual_seed(seed)
    family = index // 2
    m = Net().to(device)
    x, y = data["entrena"]
    pairs = torch.where(y[:, 2] >= 0)[0]
    rng = torch.Generator(device=device).manual_seed(seed + 300)
    opt = torch.optim.AdamW(m.parameters(), lr=0.001, fused=device == "cuda")
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.0015, total_steps=steps, pct_start=0.12
    )
    size = batch // 4
    best = float("inf")
    records = []
    for i in range(1, steps + 1):
        opt.zero_grad(set_to_none=True)
        pos = pairs[torch.randint(len(pairs), (size,), device=device, generator=rng)]
        ids = torch.cat(
            [
                pos,
                y[pos, 2].long(),
                torch.randint(len(y), (2 * size,), device=device, generator=rng),
            ]
        )
        u = torch.rand(3 * size, 15, device=device, generator=rng)
        actual = x[ids]
        target = y[ids]
        altered = augment(
            actual,
            m.points,
            torch.cat([u[:size], u]),
            family in (1, 3),
            family in (2, 3),
        )
        both = m(torch.cat([actual, altered]))
        a, b = [
            tuple(t[side] for t in both)
            for side in (slice(None, batch), slice(batch, None))
        ]
        loss = 0.5 * (score(a, target) + score(b, target))
        # Anclar diferencias observables en las curvas y estabilidad bajo cambios de luz.
        for pred in (a, b):
            pair = pred[1][:size] - pred[1][size : 2 * size]
            delta = target[:size, 6:44] - target[size : 2 * size, 6:44]
            valid = (target[:size, 5] * target[size : 2 * size, 5])[:, None]
            loss = loss + 0.15 * F.smooth_l1_loss(
                valid * pair / 0.06, valid * delta / 0.06
            )
        loss = loss + 0.3 * F.smooth_l1_loss(a[1] / 0.06, b[1] / 0.06)
        loss = loss + (a[0].softmax(1)[:, -1] - b[0].softmax(1)[:, -1]).square().mean()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        schedule.step()
        expired = i % 20 == 0 and time.monotonic() - start > limit
        if i == 1 or i % 100 == 0 or i == steps or expired:
            with torch.no_grad():
                xv, yv = data["verifica"]
                val = score(m(xv), yv).item()
            assert np.isfinite(val + loss.item())
            records.append({"step": i, "verification": val, "loss": loss.item()})
            if val < best:
                best = val
                selected = i
                weights = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in m.state_dict().items()
                }
            if expired:
                break
    return weights, {
        "index": index,
        "family": family,
        "batch": batch,
        "steps": i,
        "selected": selected,
        "seed": seed,
        "history": records,
        "train": len(y),
        "validation": len(yv),
    }
