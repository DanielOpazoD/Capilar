"""Dos problemas independientes. Distinguir un cruce y fecharlo si ocurrió."""

import time

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn


def geometry():
    angle = torch.arange(8) * (torch.pi / 4)
    ring = torch.stack([torch.cos(angle), torch.sin(angle)], 1)
    return torch.cat([torch.zeros(1, 2), 0.78 * ring[::2], 1.49 * ring])


def fields(x):
    return x[:, :, :14].reshape(-1, 38, 2, 7), x[:, :, 14:66].reshape(-1, 38, 13, 4)


def intervene(x, u, points):
    """Alterar la ganancia local en log RGB. La pareja comparte el campo exacto."""
    _ref, _p = fields(x)
    t = torch.linspace(0, 1, 38, device=x.device)[None, :, None, None]
    z = u[:, None, None]
    center = 2.6 * (z[..., :2] - 0.5) + 3 * (t - 0.5) * (z[..., 2:4] - 0.5)
    radius = 0.65 + z[..., 4:5] * 3.3
    footprint = torch.exp(
        -0.5 * ((points - center) / radius).square().sum(-1, keepdim=True)
    )
    drift = torch.sigmoid((t - z[..., 5:6]) / (0.035 + 0.18 * z[..., 6:7]))
    wave = torch.where(
        z[..., 7:8] < 0.35,
        4 * drift * (1 - drift),
        torch.where(z[..., 7:8] < 0.65, drift, t),
    )
    amp = 0.78 * (z[..., 8:9] - 0.5)
    rgb = torch.cat(
        [amp, -amp * (0.55 + 0.9 * z[..., 9:10]), 0.45 * amp * (z[..., 10:11] - 0.5)],
        -1,
    )
    field = (rgb + 0.24 * (z[..., 11:12] - 0.5)) * wave
    rim = footprint[:, :, 5:].mean(2, keepdim=True)
    distance = torch.cat([rim * (0.45 + 0.65 * z[..., 12:13]), rim * z[..., 13:14]], 2)
    delta = field * torch.cat([distance, footprint], 2)
    altered = apply_field(x, delta)
    return altered, delta


def apply_field(x, delta):
    ref, p = fields(x)
    ref = torch.cat([ref[..., :3] + delta[:, :, :2], ref[..., 3:]], -1)
    p = torch.cat([p[..., :3] + delta[:, :, 2:], p[..., 3:]], -1)
    return torch.cat([ref.flatten(2), p.flatten(2), x[:, :, 66:]], 2)


def stretch(x, scale):
    j = torch.arange(38, device=x.device)
    pos = ((j[None] + 2) / scale[:, None] - 2).clamp(0, 37)
    k = pos.long().clamp_max(36)
    b = torch.arange(len(x), device=x.device)[:, None]
    return torch.lerp(x[b, k], x[b, k + 1], (pos - k)[..., None])


class Block(nn.Module):
    def __init__(self, channels, d):
        super().__init__()
        self.norm = nn.GroupNorm(8, channels)
        self.conv = nn.Conv1d(
            channels, 2 * channels, 3, dilation=d, padding=d, padding_mode="replicate"
        )

    def forward(self, x):
        return x + F.glu(self.conv(self.norm(x)), 1)


class Net(nn.Module):
    def __init__(self, family):
        super().__init__()
        self.clock = family >= 2
        self.restore = bool(family % 2)
        self.register_buffer("points", geometry())
        self.register_buffer("axis", 0.375 + 0.25 * torch.arange(38))
        if self.restore:
            self.light = nn.Sequential(
                nn.Conv1d(92, 32, 1),
                Block(32, 1),
                Block(32, 4),
                Block(32, 8),
                nn.Conv1d(32, 45, 1),
            )
        # 92 observaciones, G/R y B/G en 13 zonas y dos perfiles de referencia.
        self.encoder = nn.Sequential(
            nn.Conv1d(122, 64, 1), *[Block(64, d) for d in (1, 2, 4, 8, 1)]
        )
        if self.clock:
            self.location = nn.Conv1d(64, 1, 1)
            self.spread = nn.Linear(192, 2)
        else:
            self.cross = nn.Linear(192, 1)
            self.deficit = nn.Conv1d(64, 1, 1)

    def correct(self, x):
        if not self.restore:
            return x, x.new_zeros((len(x), 38, 15, 3))
        raw = (
            self.light(x.transpose(1, 2))
            .transpose(1, 2)
            .reshape(-1, 38, 15, 3)
        )
        # Sesgo estimado por canal y zona. Restar solo la parte de baja frecuencia.
        delta = F.avg_pool1d(
            raw.flatten(2).transpose(1, 2), 5, 1, 2, count_include_pad=False
        )
        delta = 0.45 * torch.tanh(delta.transpose(1, 2).reshape_as(raw))
        return apply_field(x, -delta), delta

    def forward(self, x):
        fixed, delta = self.correct(x)
        ref, p = fields(fixed)
        relative = p[..., :3] - ref[:, :, 1:2, :3]
        chroma = relative[..., 1:] - relative[..., :-1]
        early = chroma[:, :3].mean(1, keepdim=True)
        scale = early.square().mean(2, keepdim=True).add(0.04).sqrt()
        features = torch.cat(
            [
                fixed,
                (chroma / scale).flatten(2),
                (chroma * early).mean(2) / scale.squeeze(2).square(),
                chroma[:, :, :5].mean(2) - chroma[:, :, 5:].mean(2),
            ],
            2,
        )
        h = self.encoder(features.clamp(-6, 6).transpose(1, 2))
        summary = torch.cat([h.mean(2), h[:, :, :5].mean(2), h[:, :, -6:].mean(2)], 1)
        if self.clock:
            logits = self.location(h).squeeze(1)
            t = (logits.softmax(1) * self.axis).sum(1)
            half = 0.04 + F.softplus(self.spread(summary))
            return torch.stack([t - half[:, 0], t, t + half[:, 1]], 1), logits, delta
        return (
            self.cross(summary).squeeze(1),
            0.1 + 0.12 * self.deficit(h).squeeze(1),
            delta,
        )


def score(out, y, clock):
    pred, sequence, _ = out
    if clock:
        # Solo recuperaciones. No hay pérdidas de tiempo ni fechas para detenciones.
        err = y[:, 1:2] - pred
        q = pred.new_tensor([0.10, 0.50, 0.90])
        pin = torch.maximum(err * q, err * (q - 1)).mean()
        axis = 0.375 + 0.25 * torch.arange(38, device=y.device)
        kernel = (-(y[:, 1:2] - axis).square() / 0.16).softmax(1)
        return (
            pin
            + 0.18 * F.cross_entropy(sequence, kernel)
            + 0.35 * err[:, 1].abs().mean()
        )
    valid = y[:, 5]
    err = F.smooth_l1_loss(
        (sequence - 0.1) / 0.08, (y[:, 6:44] - 0.1) / 0.08, reduction="none"
    )
    loss = F.binary_cross_entropy_with_logits(pred, y[:, 0])
    return loss + 0.24 * (
        valid * (err.mean(1) + err[:, -7:].mean(1))
    ).sum() / valid.sum().clamp_min(1)


def train(index, data, device, steps=2300, batch=96, limit=285.0):
    start = time.monotonic()
    seed = 300040 + index % 2
    torch.manual_seed(seed)
    family = index // 2
    m = Net(family).to(device)
    x, y = data["entrena"]
    xv, yv = data["verifica"]
    if m.clock:
        xv, yv = xv[yv[:, 0] > 0], yv[yv[:, 0] > 0]
    ids = torch.where(y[:, 0] > 0 if m.clock else y[:, 0] >= 0)[0]
    col = 44 if m.clock else 2
    pairs = ids[y[ids, col] >= 0]
    rng = torch.Generator(device=device).manual_seed(seed + 100)
    opt = torch.optim.AdamW(m.parameters(), lr=0.001, fused=device == "cuda")
    lr = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.0014, total_steps=steps, pct_start=0.1
    )
    history = []
    best = float("inf")
    n = batch // 4
    for step in range(1, steps + 1):
        opt.zero_grad(set_to_none=True)
        left = pairs[torch.randint(len(pairs), (n,), device=device, generator=rng)]
        other = ids[torch.randint(len(ids), (2 * n,), device=device, generator=rng)]
        take = torch.cat([left, y[left, col].long(), other])
        a = x[take]
        label = y[take].clone()
        u = torch.rand(3 * n, 16, device=device, generator=rng)
        u = torch.cat([u[:n], u])
        if m.clock:
            # El reloj observa también trayectorias más rápidas o lentas.
            factor = torch.where(u[:, 14] < 0.45, 0.83 + 0.34 * u[:, 15], 1.0)
            factor = torch.minimum(factor, 9.7 / label[:, 1]).clamp_min(0.80)
            a = stretch(a, factor)
            label[:, 1] *= factor
        b, field = intervene(a, u, m.points)
        full = m(torch.cat([a, b]))
        one, two = [
            tuple(z[part] for z in full)
            for part in (slice(None, batch), slice(batch, None))
        ]
        loss = 0.55 * score(one, label, m.clock) + 0.45 * score(two, label, m.clock)
        if m.restore:
            # Supervisar la perturbación conocida sin presuponer iluminación natural constante.
            loss = (
                loss
                + 0.25 * F.smooth_l1_loss((two[2] - one[2]) / 0.07, field / 0.07)
                + 0.04 * (one[2] / 0.15).square().mean()
            )
        if m.clock:
            loss = loss + 0.12 * F.smooth_l1_loss(
                (two[0] - one[0]) / 0.35, torch.zeros_like(one[0])
            )
            loss = loss + 0.06 * F.smooth_l1_loss(
                one[0][:n] / 0.4, one[0][n : 2 * n] / 0.4
            )
        else:
            loss = loss + 0.18 * F.softplus(1 - one[0][:n] + one[0][n : 2 * n]).mean()
            loss = loss + 0.30 * (one[0].sigmoid() - two[0].sigmoid()).square().mean()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        lr.step()
        expired = step % 20 == 0 and time.monotonic() - start > limit
        if step == 1 or step % 100 == 0 or step == steps or expired:
            with torch.no_grad():
                val = score(m(xv), yv, m.clock).item()
            assert np.isfinite(val + loss.item())
            history.append({"step": step, "verification": val, "loss": loss.item()})
            if val < best:
                selected = step
                best = val
                weights = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in m.state_dict().items()
                }
            if expired:
                break
    return weights, {
        "index": index,
        "seed": seed,
        "family": family,
        "batch": batch,
        "steps": step,
        "selected": selected,
        "history": history,
        "train": len(y),
        "eligible": len(ids),
        "validation": len(data["verifica"][1]),
        "validationEligible": len(yv),
    }
