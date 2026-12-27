"""Descomposición causal multicanal. Entrada única B,T,80,48,3 BGR uint8."""

import torch
from torch import nn
from torch.nn import functional as F

CHANNELS = ("tejido", "operador", "sombra", "reflejo", "huella", "deficit", "relleno")
SCALE = (1.0, 1.0, 2.0, 1.0, 1.0, 1.0, 2.0)


def block(i, o, stride=1):
    return nn.Sequential(nn.Conv2d(i, o, 3, stride, 1, bias=False), nn.GroupNorm(4, o), nn.SiLU())


class Delay(nn.Module):
    """Acumular contexto causal en cada posición. Cada norma usa solo su fotograma."""

    def __init__(self, c, d):
        super().__init__()
        self.d = d
        self.merge = nn.Sequential(
            nn.Conv2d(3 * c, c, 1, bias=False),
            nn.GroupNorm(4, c),
            nn.SiLU(),
            nn.Conv2d(c, c, 3, 1, 1, bias=False),
            nn.GroupNorm(4, c),
        )

    def forward(self, x, b, t):
        a = x.unflatten(0, (b, t))

        def past(k):
            return torch.cat(
                (a[:, :1].expand(-1, min(k, t), -1, -1, -1), a[:, : max(0, t - k)]), 1
            ).flatten(0, 1)

        return F.silu(x + self.merge(torch.cat((x, past(self.d), past(self.d * 2)), 1)))


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        assert index in (0, 1, 2)
        self.index = index
        self.encoder1 = nn.Sequential(block((3, 9, 12)[index], 24, 2), block(24, 24))
        self.encoder2 = nn.Sequential(block(24, 40, 2), block(40, 40))
        self.encoder3 = nn.Sequential(block(40, 64, 2), block(64, 64))
        self.time = nn.ModuleList(
            [
                Delay(64, d)
                for d in ((1, 2, 4, 8, 16) if index == 1 else (1, 2, 3, 6, 12, 8) if index else [])
            ]
        )
        self.up2 = nn.Sequential(block(104, 48), block(48, 32))
        self.up1 = nn.Sequential(block(56, 32), block(32, 24))
        self.maps = nn.Conv2d(24, 7, 1)
        self.scalar = nn.Sequential(nn.Linear(64 + 24 + 7, 64), nn.SiLU(), nn.Linear(64, 2))

    def forward(self, frames):
        b, t = frames.shape[:2]
        a = frames.float() * (1.0 / 255)
        bands = [(a - 0.4) * 3.0]
        if self.index:
            lag = 2 if self.index == 1 else 4
            prev = torch.cat(
                (a[:, :1].expand(-1, min(lag, t), -1, -1, -1), a[:, : max(t - lag, 0)]), 1
            )
            bands.extend(
                [((a - a[:, :1]) * 5.0).clamp(-2.0, 2.0), ((a - prev) * 6.0).clamp(-2.0, 2.0)]
            )
            if self.index == 2:
                od = torch.log(0.05 + a)
                chrom = od - od.mean(-1, keepdim=True)
                bands.append(((chrom - chrom[:, :1]) * 9.0).clamp(-2.0, 2.0))
        x = torch.cat(bands, -1).flatten(0, 1).permute(0, 3, 1, 2)
        a = self.encoder1(x)
        m = self.encoder2(a)
        h = self.encoder3(m)
        for op in self.time:
            h = op(h, b, t)

        def up(v):
            return F.interpolate(v, scale_factor=2.0, mode="nearest")

        u = self.up2(torch.cat((m, up(h)), 1))
        v = self.up1(torch.cat((a, up(u)), 1))
        logits = self.maps(v).float()
        pred = logits.sigmoid()
        # Atención suave a la huella predicha, sin acceso a su identidad real.
        weight = 0.002 + pred[:, 4:5] * pred[:, 0:1] * (1.0 - pred[:, 1:2]) * (
            1.0 - 0.7 * pred[:, 3:4]
        )
        local = (v.float() * weight).sum((-2, -1)) / weight.sum((-2, -1))
        features = torch.cat((h.float().mean((-2, -1)), local, pred.mean((-2, -1))), 1)
        scores = self.scalar(features).float()
        return logits.unflatten(0, (b, t)), scores.unflatten(0, (b, t))


def reference(labels, frames):
    b, t = frames.shape[:2]

    def down(x):
        return F.avg_pool2d(x.float().flatten(0, 1).permute(0, 3, 1, 2), 2).unflatten(0, (b, t))

    y = down(labels) / 255.0
    clear = down((frames.amax(-1, keepdim=True) < 251) & (frames.amin(-1, keepdim=True) > 3))
    # Donde el canal se recorta o el reflejo domina se suspende la supervisión fisiológica.
    reliable = (clear > 0.90) & (y[:, :, 3:4] < 0.9)
    return y, reliable


def loss(logits, scores, y, reliable, g):
    valid, time, d, has = g.unbind(-1)
    post = (valid * (time >= 0))[:, :, None, None, None]
    support = valid[:, :, None, None, None]
    visible = post * reliable
    mask = torch.cat((support.expand(-1, -1, 4, *y.shape[-2:]), visible.expand(-1, -1, 3, -1, -1)), 2)
    scale = y.new_tensor(SCALE)[None, None, :, None, None]
    target = (scale * y).clamp(0.0, 1.0)
    dims = (0, 1, 3, 4)
    # Penalizar errores en las estructuras pequeñas sin convertir una sombra en tejido otra vez.
    pred = logits.sigmoid()
    density = (1.0 + 5.0 * target) * mask
    bce = F.binary_cross_entropy_with_logits(logits, target, reduction="none")
    ce = (density * bce).sum(dims) / density.sum(dims).clamp_min(1.0)
    both = (pred * target * mask).sum(dims)
    dice = 1.0 - (2 * both + 1.0) / (((pred.square() + target.square()) * mask).sum(dims) + 1.0)
    pixel = (ce + 0.65 * dice).mean()
    # Cruce ya producido y déficit global son supervisión auxiliar, nunca entradas.
    select = valid * (time >= 0.50)
    crossed = ((d <= 0.100001) & (has > 0)).float()
    cls = F.binary_cross_entropy_with_logits(scores[:, :, 1], crossed, reduction="none")
    reg = F.smooth_l1_loss(scores[:, :, 0].sigmoid(), d, reduction="none", beta=0.06) * has
    aux = ((cls + 2.0 * reg) * select).sum() / select.sum().clamp_min(1.0)
    return pixel + 0.11 * aux
