"""Distribución ordenada del color residual, déficit y reloj condicional de hasta 9,90 s."""

import torch
import torch.nn.functional as F
from torch import nn

K = 13


def lab_a(x):
    # sRGB, D65 aproximados. No suponer una calibración colorimétrica de la cámara.
    red, green, blue = torch.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4).unbind(-1)
    X = (0.4124564 * red + 0.3575761 * green + 0.1804375 * blue) / 0.95047
    Y = 0.2126729 * red + 0.7151522 * green + 0.072175 * blue

    def f(z):
        return torch.where(
            z > (6 / 29) ** 3, z.clamp_min(1.0e-6) ** (1.0 / 3), z * (841 / 108) + 4 / 29
        )

    return (500 * (f(X) - f(Y)))[..., None]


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
        self.cell = nn.Sequential(layer(3 * 10 + 6 + 1 + 4, 80), layer(80, 48))
        self.local = nn.Linear(48, 2)
        n = 112
        self.frame = layer(48 * 2 + 2, n)
        self.temporal = nn.Sequential(
            *(Window(n, d) for d in [(1, 2, 4, 8, 16), (1, 3, 5, 9, 14), (2, 4, 8, 12, 16)][index])
        )
        self.trace = nn.Linear(n, 2)
        self.residual = head(n, 8)
        self.timer = head(n, 3)
        self.register_buffer("scale", torch.tensor([12.0, 12.0, 12.0, 0.32, 0.22, 0.18]))

    def forward(self, rgb, ref, clean, visibility):
        x = rgb / 255.0
        r = ref[:, None] / 255.0

        def ld(x):
            val = torch.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
            return val.clamp_min(0.001).log()

        raw = x - r
        log = ld(x) - ld(r)
        chrom = log - log.mean(-1, keepdim=True)
        a = lab_a(x) - lab_a(r)
        f = torch.cat((raw * 12, chrom * 10, a / 6.0, (r.expand_as(x) - 0.46) * 3), -1).clamp(-6, 6)
        core = f[:, :, :K]
        ring = f[:, :, 13:21]
        adjacent = torch.cat((ring.mean(2, keepdim=True), ring[:, :, ::2], ring), 2)
        shaft = f[:, :, 21:36].mean(2, keepdim=True).expand_as(core)
        optical = (clean / self.scale).clamp(-6, 6)
        # Contraste local con falange. Restar descontando movimiento común solo en una de las vistas.
        gr = log[:, :, :, 1] - log[:, :, :, 0]
        rel = gr[:, :, :K] - gr[:, :, 21:36].mean(2, keepdim=True)
        d = self.lookback
        vel = rel - torch.cat((rel[:, :1].expand(-1, d, -1), rel[:, :-d]), 1)
        rates = torch.stack(
            (
                rel * 8,
                vel * 13,
                (rel - rel[:, :4].mean(1, keepdim=True)) * 6,
                (raw[:, :, :K, 1] - raw[:, :, 21:36, 1].mean(2, keepdim=True)) * 18,
            ),
            -1,
        ).clamp(-6, 6)
        if self.index == 0:
            optical = torch.zeros_like(optical)
        if self.index == 2:
            core = core - 0.5 * (adjacent + shaft)
        z = self.cell(torch.cat((core, adjacent, shaft, optical, visibility[..., None], rates), -1))
        local = self.local(z)
        h = self.frame(torch.cat((z[:, :, :5].mean(2), z[:, :, 5:].mean(2), local.mean(2)), -1))
        u = self.temporal(h)
        curve = self.trace(u)
        pooled = torch.cat(
            [
                u[:, i:j].mean(1)
                for i, j in ((0, 4), (4, 11), (11, 20), (20, 29), (29, 35), (35, 37), (37, 38))
            ],
            -1,
        )
        v = self.residual(pooled)
        return (
            v[:, 0],
            ordered(v[:, 1:4], 0.08, 0.075),
            ordered(v[:, 4:7], 1.0, 1.25),
            ordered(self.timer(pooled), 6.0, 2.5),
            curve,
            local,
            15.0 + 7.0 * v[:, 7],
        )


def loss(net, rgb, ref, clean, vis, label, truth):
    logit, dq, gq, tq, curve, local, amp = net(rgb, ref, clean, vis)
    valid, yes, cross, changing, full = label.unbind(1)

    def avg(value, wt):
        return (value * wt).sum() / wt.sum().clamp_min(1)

    def quantile(p, y, wt):
        err = y[:, None] - p
        q = p.new_tensor([0.10, 0.50, 0.90])
        return avg(torch.maximum(err * q, err * (q - 1)).mean(1), wt)

    event = avg(F.binary_cross_entropy_with_logits(logit, yes, reduction="none"), valid)
    v = valid.reshape(-1, 6)
    score = logit.reshape(-1, 6)
    margin = score[:, [0, 2]] - score[:, [1, 3]]
    rank = avg(F.softplus(0.65 - margin), v[:, [0, 2]] * v[:, [1, 3]])
    # El reloj nunca recibe el tiempo virtual de una detención ni el de un nulo.
    timed = quantile(tq, cross, valid * yes) + 0.35 * avg(
        F.smooth_l1_loss(tq[:, 1], cross, beta=0.35, reduction="none"), valid * yes
    )
    d = truth[:, :, 13]
    g = truth[:, :, 28]
    # Media de centros 9,25 / 9,50 / 9,75. Esta cantidad no sustituye el criterio del cruce.
    final = quantile(dq, d[:, -3:].mean(1), valid) * 16 + quantile(gq, g[:, -3:].mean(1), valid)
    trace = avg(
        (
            ((curve[..., 0].sigmoid() - d).abs() / (0.09 + d))
            + ((curve[..., 1] * 8 - g).abs() / (2 + g))
        ).mean(1),
        valid,
    )
    y = truth[:, :, :K]
    z = truth[:, :, 14:27]
    spatial = avg(
        (
            ((local[..., 0].sigmoid() - y).abs() / (0.13 + y))
            + ((local[..., 1] * 8 - z).abs() / (2 + z))
        ).mean((1, 2)),
        valid,
    )
    size = avg((amp - full).abs(), valid * changing)
    return (
        event + 0.45 * rank + 0.57 * timed + 1.32 * final + 0.38 * trace + 0.17 * spatial + 0.024 * size
    )
