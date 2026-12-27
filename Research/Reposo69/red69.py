"""Clasificación del cruce y estimación del tiempo solo al concluir la ventana de observación."""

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


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.index = index
        self.lookback = (1, 2, 4)[index]
        # Diferencia, log cromático, a*, color de reposo. Vistas predefinidas, sin etiquetas en inferencia.
        self.cell = nn.Sequential(layer(10 * 3 + 6 + 1, 80), layer(80, 48))
        self.local = nn.Linear(48, 1)
        self.frame = layer(48 * 2 + 1, 144)
        self.temporal = nn.Sequential(
            *(Window(144, d) for d in [(1, 2, 4, 8, 16), (2, 3, 6, 9, 15), (1, 4, 8, 12, 16)][index])
        )
        self.deficit = nn.Linear(144, 1)
        self.head = nn.Sequential(
            layer(144 * 5, 192), nn.Dropout(0.15), layer(192, 80), nn.Linear(80, 3)
        )
        self.register_buffer("scale", torch.tensor([12.0, 12.0, 12.0, 0.32, 0.22, 0.18]))

    def forward(self, rgb, ref, clean, visibility):
        x = rgb / 255.0
        r = ref[:, None] / 255.0
        raw = x - r
        log = torch.log(x + 0.035) - torch.log(r + 0.035)
        chrom = log - log.mean(-1, keepdim=True)
        a = lab_a(x) - lab_a(r)
        f = torch.cat((raw * 12, chrom * 22, a / 6.0, (r.expand_as(x) - 0.46) * 3), -1).clamp(-6, 6)
        core = f[:, :, :13]
        ring = f[:, :, 13:21]
        adjacent = torch.cat((ring.mean(2, keepdim=True), ring[:, :, ::2], ring), 2)
        shaft = f[:, :, 21:36].mean(2, keepdim=True).expand_as(core)
        optical = (clean / self.scale).clamp(-6, 6)
        if self.index == 0:
            optical = torch.zeros_like(optical)
        elif self.index == 1:
            core, adjacent, shaft = (
                torch.zeros_like(core),
                torch.zeros_like(adjacent),
                torch.zeros_like(shaft),
            )
        else:
            core = core - 0.5 * (adjacent + shaft)
        z = self.cell(torch.cat((core, adjacent, shaft, optical, visibility[..., None]), -1))
        local = self.local(z)[..., 0].sigmoid()
        h = self.frame(
            torch.cat((z[:, :, :5].mean(2), z[:, :, 5:].mean(2), local.mean(2, keepdim=True)), -1)
        )
        u = self.temporal(h)
        deficit = self.deficit(u)[..., 0].sigmoid()
        pooled = torch.cat(
            [u[:, a:b].mean(1) for a, b in ((0, 5), (5, 13), (13, 21), (21, 31), (31, 38))], -1
        )
        v = self.head(pooled)
        return v[:, 0], 5.0 + 3.0 * v[:, 1], 0.04 + F.softplus(v[:, 2]), deficit, local


def loss(net, rgb, ref, clean, vis, label, truth):
    logit, t, scale, curve, local = net(rgb, ref, clean, vis)
    valid, yes, cross, changing = label.unbind(1)

    def avg(value, wt):
        return (value * wt).sum() / wt.sum().clamp_min(1)

    # "cross" de un gemelo es solo un contrafactual auxiliar para aprender la velocidad compartida.
    # La etiqueta de cruce permanece en cero, incluso si la curva empezó como un caso rápido.
    event = avg(F.binary_cross_entropy_with_logits(logit, yes, reduction="none"), valid)
    v = valid.reshape(-1, 6)
    score = logit.reshape(-1, 6)
    margin = score[:, [0, 2]] - score[:, [1, 3]]
    rank = avg(F.softplus(0.65 - margin), v[:, [0, 2]] * v[:, [1, 3]])
    err = (t - cross).abs()
    timed = avg(F.smooth_l1_loss(t, cross, beta=0.4, reduction="none"), valid * changing * (yes + 0.2))
    quality = avg((err.detach() + 0.05) / scale + scale.log(), valid * yes)
    d = truth[:, :, -1]
    trace = avg(((curve - d).abs() / (0.09 + d)).mean(-1), valid)
    spatial = avg(((local - truth[:, :, :K]).abs() / (0.13 + truth[:, :, :K])).mean((1, 2)), valid)
    return event + 0.47 * rank + 0.47 * timed + 0.08 * quality + 0.64 * trace + 0.36 * spatial
