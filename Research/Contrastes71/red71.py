"""Tres vistas del mismo vídeo y reconstrucción de los desenlaces alternativos."""

import torch
import torch.nn.functional as F
from torch import nn

K = 13


def layer(a, b):
    return nn.Sequential(nn.Linear(a, b), nn.LayerNorm(b), nn.SiLU())


class Window(nn.Module):
    def __init__(self, n, d):
        super().__init__()
        self.jump = d
        self.f = nn.Sequential(layer(3 * n, 2 * n), nn.Dropout(0.12), nn.Linear(2 * n, n))

    def forward(self, h):
        # El soporte es siempre interior a los 9,9 s observados, sin completar con el futuro del archivo.
        d = self.jump
        left = torch.cat((h[:, :1].expand(-1, d, -1), h[:, :-d]), 1)
        right = torch.cat((h[:, d:], h[:, -1:].expand(-1, d, -1)), 1)
        return h + 0.5 * self.f(torch.cat((h, h - left, h - right), -1))


def ordered(v, bias, scale):
    """Cuantiles 10, 50 y 90 en la misma unidad que el profesor."""
    center = bias + scale * v[:, 0]
    return torch.stack(
        (center - scale * F.softplus(v[:, 1]), center, center + scale * F.softplus(v[:, 2])), 1
    )


def head(n, out):
    return nn.Sequential(layer(7 * n, 160), nn.Dropout(0.20), layer(160, 64), nn.Linear(64, out))


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.index = index
        self.lookback = (1, 2, 4)[index]
        self.cell = nn.Sequential(layer(24 + 12, 80), layer(80, 48))
        self.local = nn.Linear(48, 2)
        n = 112
        self.frame = layer(48 * 2 + 2, n)
        self.temporal = nn.Sequential(
            *(Window(n, d) for d in [(1, 2, 4, 8, 16), (1, 3, 5, 9, 14), (2, 4, 8, 12, 16)][index])
        )
        self.trace = nn.Linear(n, 2)
        # El escenario sin cambio de tejido es el origen de los otros dos.
        self.twin = nn.Sequential(layer(n, 64), nn.Linear(64, 5))
        self.residual = head(n, 11)
        self.timer = head(n, 3)
        self.compare = nn.Sequential(layer(12, 24), nn.Linear(24, 1))
        self.register_buffer(
            "scale",
            torch.tensor([16.0] * 12 + [55.0] * 3 + [0.45, 4.0, 0.6, 25.0, 25.0, 10.0, 0.4, 0.25, 1.0]),
        )
        self.register_buffer("base", torch.tensor([0.0] * 12 + [140.0, 105.0, 85.0] + [0.0] * 9))

    def forward(self, x):
        v = (x - self.base) / self.scale
        core, ring, shaft, prior = v[..., :3], v[..., 3:6], v[..., 6:9], v[..., 9:12]
        rel = core - shaft
        d = self.lookback
        vel = rel - torch.cat((rel[:, :1].expand(-1, d, -1, -1), rel[:, :-d]), 1)
        if self.index == 0:
            v = torch.cat((v[..., :20], torch.zeros_like(v[..., 20:23]), v[..., 23:]), -1)
        if self.index == 2:
            v = torch.cat((core - 0.5 * (ring + shaft), v[..., 3:]), -1)
        f = torch.cat((v, rel, 4 * (core - prior), 2 * vel, core - ring), -1)
        z = self.cell(f.clamp(-6, 6))
        local = self.local(z)
        h = self.frame(torch.cat((z[:, :, :5].mean(2), z[:, :, 5:].mean(2), local.mean(2)), -1))
        u = self.temporal(h)
        curve = self.trace(u)
        b = self.twin(u)
        illumination = 10 * b[..., 2:3]
        camera = torch.cat((illumination + 8 * b[..., :2], illumination), -1)
        deficits = 0.25 * b[..., 3:]
        measured = x[..., 1].mean(2, keepdim=True)
        distances = (camera - measured).abs()
        contrast = torch.cat(
            [distances[:, i:j].mean(1) for i, j in ((0, 20), (20, 29), (29, 35), (35, 38))], 1
        )
        pooled = torch.cat(
            [
                u[:, i:j].mean(1)
                for i, j in ((0, 4), (4, 11), (11, 20), (20, 29), (29, 35), (35, 37), (37, 38))
            ],
            -1,
        )
        out = self.residual(pooled)
        logit = out[:, 0] + self.compare(contrast.detach()).squeeze(1)
        return (
            logit,
            ordered(out[:, 1:4], 0.08, 0.075),
            ordered(out[:, 4:7], 1.0, 1.25),
            ordered(self.timer(pooled), 7.65, 1.35),
            curve,
            local,
            15.0 + 7 * out[:, 7],
            camera,
            deficits,
            ordered(out[:, 8:11], 0.08, 0.075),
        )


def loss(net, x, label, truth):
    logit, dq, gq, tq, curve, local, amp, camera, deficits, minimum = net(x)
    valid, yes, cross, changing, full = label.unbind(1)

    def avg(value, wt):
        return (value * wt).sum() / wt.sum().clamp_min(1)

    def quantile(p, y, wt):
        err = y[:, None] - p
        q = p.new_tensor([0.1, 0.5, 0.9])
        return avg(torch.maximum(err * q, err * (q - 1)).mean(1), wt)

    event = avg(F.binary_cross_entropy_with_logits(logit, yes, reduction="none"), valid)
    v = valid.reshape(-1, 6)
    score = logit.reshape(-1, 6)
    margin = score[:, [0, 2]] - score[:, [1, 3]]
    rank = avg(F.softplus(0.65 - margin), v[:, [0, 2]] * v[:, [1, 3]])
    timed = quantile(tq, cross, valid * yes) + 0.38 * avg(
        F.smooth_l1_loss(tq[:, 1], cross, beta=0.35, reduction="none"), valid * yes
    )
    d = truth[:, :, 13]
    g = truth[:, :, 27]
    final = (
        quantile(dq, d[:, -3:].mean(1), valid) * 11
        + quantile(gq, g[:, -3:].mean(1), valid)
        + quantile(minimum, d.amin(1), valid) * 6
    )
    trace = avg(
        (
            ((0.25 * curve[..., 0] - d).abs() / (0.09 + d.abs()))
            + ((curve[..., 1] * 8 - g).abs() / (2 + g.abs()))
        ).mean(1),
        valid,
    )
    y = truth[:, :, :K]
    z = truth[:, :, 14:27]
    spatial = avg(
        (
            ((0.25 * local[..., 0] - y).abs() / (0.13 + y.abs()))
            + ((local[..., 1] * 8 - z).abs() / (2 + z.abs()))
        ).mean((1, 2)),
        valid,
    )
    size = avg((amp - full).abs(), valid * changing)
    # Solo la función objetivo conoce los hermanos. Los miembros 4 y 5 no tienen par de cruce.
    p = torch.arange(len(x), device=x.device)
    idx = p % 6
    start = p - idx
    ref = start + idx.clamp_max(3) // 2 * 2
    choices = torch.stack((ref, ref + 1, start + 4), 1)
    mask = valid[:, None] * valid[choices]
    pair = (idx < 4).float()[:, None]
    mask = torch.cat((mask[:, :2] * pair, mask[:, 2:]), 1)
    target = x[..., 1].mean(2)[choices].transpose(1, 2)
    twin_d = d[choices[:, :2]].transpose(1, 2)
    opt = avg((camera - target).abs().mean(1), mask)
    phys = avg(((deficits - twin_d).abs() / (0.10 + twin_d.abs())).mean(1), mask[:, :2])
    return (
        event
        + 0.46 * rank
        + 0.69 * timed
        + 1.24 * final
        + 0.43 * trace
        + 0.18 * spatial
        + 0.024 * size
        + 0.13 * opt
        + 0.35 * phys
    )
