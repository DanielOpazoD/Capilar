"""Seguimiento de puntos del tejido y decodificación temporal causal desde imágenes BGR, sin reloj."""

import torch
from torch import nn
from torch.nn import functional as F

K = 13


def conv(i, o, s=1):
    return nn.Sequential(nn.Conv2d(i, o, 3, s, 1, bias=False), nn.GroupNorm(4, o), nn.SiLU())


def past(x, d):
    return torch.cat(
        (x[:, :1].expand(-1, min(d, x.size(1)), *x.shape[2:]), x[:, : max(0, x.size(1) - d)]), 1
    )


class Temporal(nn.Module):
    """Causal en T. Mezcla de observaciones por zona, y resumen ponderado entre zonas."""

    def __init__(self, w, d):
        super().__init__()
        self.d = d
        self.mix = nn.Sequential(nn.LayerNorm(w * 4), nn.Linear(w * 4, w), nn.SiLU(), nn.Linear(w, w))
        self.conf = nn.Linear(w, 1)

    def forward(self, x, vis):
        weight = (self.conf(x).float() + vis.log()).softmax(2)
        context = (weight * x).sum(2, keepdim=True).expand_as(x)
        return x + self.mix(torch.cat([x, past(x, self.d), past(x, self.d * 2), context], -1))


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        assert index in (0, 1, 2)
        self.index = index
        self.a = nn.Sequential(conv(9, 20, 2), conv(20, 20))
        self.b = nn.Sequential(conv(20, 36, 2), conv(36, 36))
        self.c = nn.Sequential(conv(36, 60, 2), conv(60, 60))
        self.memory = nn.Sequential(nn.Conv2d(180, 60, 1), nn.GroupNorm(4, 60), nn.SiLU(), conv(60, 60))
        self.fuse = nn.Sequential(conv(96, 40), conv(40, 32))
        self.decode = nn.Sequential(conv(52, 32), conv(32, 24))
        self.heat = nn.Conv2d(24, K, 1)
        self.seen = nn.Linear(24, 1)
        width = 64
        self.input = nn.Sequential(nn.Linear(24 + 12 + 60 + 3, width), nn.LayerNorm(width), nn.SiLU())
        self.layers = nn.ModuleList(
            [Temporal(width, d) for d in [(1, 2, 4, 8, 12), (1, 2, 3, 6, 10), (1, 2, 4, 7, 12)][index]]
        )
        self.zone = nn.Sequential(nn.LayerNorm(width), nn.Linear(width, 5))
        self.globalout = nn.Sequential(
            nn.LayerNorm(width), nn.Linear(width, 64), nn.SiLU(), nn.Linear(64, 5)
        )
        yy, xx = torch.meshgrid(torch.arange(40), torch.arange(24), indexing="ij")
        self.register_buffer("coords", torch.stack((xx, yy), 2).float().reshape(960, 2) * 2 + 0.5)

    def forward(self, frames):
        b, t = frames.shape[:2]
        x = frames.float() / 255.0
        ref = past(x, (2, 4, 7)[self.index])
        # Ninguna banda resta directamente la primera imagen del archivo.
        log = torch.log(x + 0.04)
        chrom = log - log.mean(-1, keepdim=True)
        third = (
            chrom * 3
            if self.index == 0
            else ((x - past(x, 1 if self.index == 1 else 11)) * 5).clamp(-2, 2)
        )
        a = self.a(
            torch.cat(((x - 0.4) * 3, ((x - ref) * 6).clamp(-2, 2), third), -1)
            .flatten(0, 1)
            .permute(0, 3, 1, 2)
        )
        mid = self.b(a)
        deep = self.c(mid).unflatten(0, (b, t))
        mem = self.memory(torch.cat((deep, past(deep, 2), past(deep, 6)), 2).flatten(0, 1))

        def up(v):
            return F.interpolate(v, scale_factor=2.0, mode="nearest")

        low = self.fuse(torch.cat([up(mem), mid], 1))
        f = self.decode(torch.cat([up(low), a], 1))
        logits = self.heat(f).flatten(2).float()
        with torch.autocast(device_type="cuda", enabled=False):
            attn = logits.softmax(-1)
            xy = attn @ self.coords
            # Muestrear el color en el punto material y dos vecindades del mismo instante.
            # Una comparación de color RGB no equivale a medir concentración de hemoglobina.
            small = F.avg_pool2d(x.flatten(0, 1).permute(0, 3, 1, 2), 2)
            if self.index == 1:
                small = small.square()
            color = torch.log(small + 0.025)
            color = color - color.mean(1, keepdim=True)
            local = F.avg_pool2d(color, 5, 1, 2, count_include_pad=False)
            surround = F.avg_pool2d(color, 13, 1, 6, count_include_pad=False)
            signal = torch.cat(
                (small * 2, color * 4, (color - local) * 22, (color - surround) * 16), 1
            ).clamp(-3.0, 3.0)
            samples = attn @ torch.cat((f.float(), signal), 1).flatten(2).transpose(1, 2)
        visibility = self.seen(samples[:, :, :24]).float()
        v = (0.025 + 0.975 * visibility.sigmoid()).unflatten(0, (b, t))
        globalfeatures = mem.float().mean((-2, -1))[:, None].expand(-1, K, -1)
        # Separar oclusión de magnitud de blanqueamiento.
        inp = torch.cat(
            [
                samples * v.flatten(0, 1),
                globalfeatures,
                (xy - xy.mean(1, keepdim=True)) * 0.17,
                visibility.sigmoid(),
            ],
            2,
        )
        h = self.input(inp.unflatten(0, (b, t)))
        for op in self.layers:
            h = op(h, v)
        zone = self.zone(h).float()
        globalres = self.globalout((v * h).sum(2) / v.sum(2)).float()
        return (
            logits.unflatten(0, (b, t)),
            xy.unflatten(0, (b, t)),
            visibility.unflatten(0, (b, t)).squeeze(-1),
            zone,
            globalres,
        )


def decoded(raw):
    _, xy, v, z, g = raw
    # Por zona: x, y, visible, déficit, actividad reciente, x/y retrospectivas, probabilidad de cruce.
    points = torch.cat(
        [xy, v.sigmoid()[..., None], z[..., :2].sigmoid(), xy + z[..., 2:4], z[..., 4:].sigmoid()], -1
    )
    # Global: retirada firmada cerca de cero, cruce, T90 estimado, déficit, lapso desde el cruce.
    q = torch.stack(
        (
            g[..., 0].tanh(),
            g[..., 1].sigmoid(),
            g[..., 2] * 2 + 5.5,
            g[..., 3].sigmoid(),
            g[..., 4] * 2 + 2.0,
        ),
        -1,
    )
    return points, q


def loss(net, x, z, g, paired=False):
    with torch.autocast("cuda", enabled=x.is_cuda, dtype=torch.bfloat16):
        raw = net(x)
    heat, xy, vis, zone, globalres = raw
    points, q = decoded(raw)
    valid, t, d, passed, goal, release = g.unbind(-1)
    cover = z[..., 2]
    positive = goal > 0.0
    visible = valid * (t >= release)
    late = valid * (t >= 3.0)

    def avg(x, w):
        return (x * w).sum() / w.expand_as(x).sum().clamp_min(1.0)

    def reg(delta, beta=0.12):
        return F.smooth_l1_loss(delta, torch.zeros_like(delta), reduction="none", beta=beta)

    def ce(logits, target):
        return F.binary_cross_entropy_with_logits(logits, target, reduction="none")

    target = z[..., :2]
    # Distribución objetivo gaussiana sobre cada región.
    with torch.no_grad():
        squared = (
            target.square().sum(-1, keepdim=True)
            + net.coords.square().sum(-1)
            - 2 * (target @ net.coords.T)
        )
        p = (-squared / (2 * 1.18**2)).softmax(-1)
    track = (valid * (t >= -1.5))[..., None] * (0.10 + 0.9 * cover)
    loc = avg(-(p * heat.log_softmax(-1)).sum(-1), track)
    loc = loc + 0.17 * avg(reg(xy - target, 0.55).mean(-1), track)
    loc = loc + 0.045 * avg(
        reg(points[..., 5:7] - target[:, :1], 0.7).mean(-1), visible[..., None] * (t[..., None] < 1.65)
    )
    view = avg(ce(vis, cover), valid[..., None] * (1.0 + 3 * (t[..., None].abs() < 0.6)))
    onset = avg(reg(q[..., 0] - t.clamp(-1, 1)), valid * (1.0 + 5 * (t.abs() < 1)))
    weight = visible[..., None] * cover
    deficit = avg(reg(points[..., 3] - z[..., 3], 0.035), weight)
    trend = (past(z[..., 3], 2) - z[..., 3]).clamp_min(0)
    activity = avg(reg(points[..., 4] - trend, 0.025), weight)
    total = avg(reg(q[..., 3] - d, 0.03), visible)
    # Supervisión de cruce por zona y total. Los prefijos idénticos conservan la misma etiqueta.
    localtruth = ((z[..., 3] <= 0.1000001) & (z[..., 3] > 0)).float()
    local = avg(ce(zone[..., 4], localtruth), weight)
    cross = avg(ce(globalres[..., 1], passed), visible * (1.0 + 2 * (t > 5)))
    # Cronometría separada de la decisión. Los controles sin cruce no reciben un T90.
    time = avg(reg(q[..., 2] - goal, 0.28), positive * late * (1.0 + 2 * passed))
    delta = avg(reg(q[..., 4] - (t - goal), 0.28), passed * valid)
    pair = 0.0
    if paired:
        enough = (valid[::4] > 0) & (t[::4] > goal[::4] + 0.65)
        pair = avg(F.softplus(1.0 - (globalres[::4, :, 1] - globalres[1::4, :, 1])), enough.float())
    return (
        0.50 * loc
        + 0.5 * view
        + 0.9 * onset
        + 2.8 * deficit
        + 1.7 * activity
        + 2.4 * total
        + 0.28 * local
        + cross
        + 0.20 * time
        + 0.29 * delta
        + 0.23 * pair
    )
