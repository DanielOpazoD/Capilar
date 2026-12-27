"""Lectores independientes de bandas sobre el registro común. Solo PyTorch en el contenedor."""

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


VIEWS = ("RB", "G", "RGB")
FAMILIES = ("nivel", "densidad", "robusta")


def columns(view):
    return [3 * j + c for j in range(5) for c in ((0, 2), (1,), (0, 1, 2))[view]]


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        if index not in range(9):
            raise ValueError("Lector fuera de rango")
        self.family, self.view = divmod(index, 3)
        self.lookback = (1, 2, 4)[self.family]
        self.register_buffer("bands", torch.tensor(columns(self.view)))
        c = len(columns(self.view)) // 5
        # Cinco medidas directas, cinco contrastes y las diferencias de bandas adyacentes.
        self.cell = nn.Sequential(layer(10 * c + 2 * (c - 1), 64), nn.Dropout(0.08), layer(64, 40))
        self.local = nn.Linear(40, 1)
        n = 80
        self.frame = layer(3 * 40 + 1, n)
        self.temporal = nn.Sequential(
            *(Window(n, d) for d in ((1, 2, 4, 8, 16), (1, 3, 5, 9, 14), (2, 4, 6, 12, 16))[self.family])
        )
        self.trace = nn.Linear(n, 2)
        self.residual = head(n, 8)
        self.timer = head(n, 3)

    def features(self, x):
        # Descartar los demás canales ANTES de normalizar, seleccionar regiones o derivar.
        raw = x.index_select(-1, self.bands)
        core, ring, shaft, prior, ref = raw.chunk(5, -1)
        rel = core - shaft
        d = self.lookback
        velocity = rel - torch.cat((rel[:, :1].expand(-1, d, -1, -1), rel[:, :-d]), 1)
        initial = rel[:, :5].mean(1, keepdim=True).expand_as(rel)
        if self.family == 1:
            # Aproximación logarítmica por canal. La referencia física local solo está en el centro.
            correction = 128 * torch.log1p((core / (ref + 16)).clamp_min(-0.98))
        elif self.family == 2:
            # Acotar una región brillante aislada sin perder los niveles absolutos.
            center = rel.median(2, keepdim=True).values
            correction = center + (rel - center).clamp(-3, 3)
        else:
            correction = 0.5 * (core + prior) - ring
        parts = [
            core,
            ring,
            shaft,
            prior,
            (ref - 120) * 0.22,
            rel,
            core - ring,
            velocity * 2,
            initial,
            correction,
        ]
        if self.view != 1:
            parts.extend([torch.diff(rel, dim=-1) * 1.7, torch.diff(core - ring, dim=-1) * 1.7])
        return (torch.cat(parts, -1) / 14).clamp(-6, 6)

    def forward(self, x):
        z = self.cell(self.features(x))
        local = self.local(z).squeeze(-1)
        h = self.frame(
            torch.cat(
                (
                    z[:, :, :5].mean(2),
                    z[:, :, 5:].mean(2),
                    z.std(2, correction=0),
                    local.mean(2, keepdim=True),
                ),
                -1,
            )
        )
        u = self.temporal(h)
        pooled = torch.cat(
            [
                u[:, i:j].mean(1)
                for i, j in ((0, 4), (4, 11), (11, 20), (20, 29), (29, 34), (34, 36), (36, 38))
            ],
            -1,
        )
        out = self.residual(pooled)
        return (
            out[:, 0],
            ordered(out[:, 1:4], 0.08, 0.075),
            ordered(self.timer(pooled), 7.65, 1.35),
            ordered(out[:, 4:7], 0.08, 0.075),
            self.trace(u),
            0.25 * local,
            15 + 7 * out[:, 7],
        )


def loss(net, x, label, truth):
    logit, dq, tq, minimum, curve, local, amp = net(x)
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
    # El verde latente solo supervisa el entrenamiento, incluso cuando se predice sin verde.
    final = quantile(dq, d[:, -3:].mean(1), valid) * 10 + quantile(minimum, d.amin(1), valid) * 7
    trace = avg(
        (
            ((0.25 * curve[..., 0] - d).abs() / (0.08 + d.abs()))
            + 0.4 * ((8 * curve[..., 1] - g).abs() / (2 + g.abs()))
        ).mean(1),
        valid,
    )
    y = truth[:, :, :K]
    spatial = avg(((local - y).abs() / (0.13 + y.abs())).mean((1, 2)), valid)
    size = avg((amp - full).abs(), valid * changing)
    return (
        event + 0.57 * rank + 0.81 * timed + 1.15 * final + 0.62 * trace + 0.25 * spatial + 0.02 * size
    )
