"""Restitución local sin reloj y lector temporal causal sin propagación del gradiente a la óptica."""

import torch
from torch import nn
from torch.nn import functional as F

K = 13


def past(x, d):
    return torch.cat(
        (x[:, :1].expand(-1, min(x.shape[1], d), *x.shape[2:]), x[:, : max(0, x.shape[1] - d)]), 1
    )


def block(n, w):
    return nn.Sequential(nn.Linear(n, w), nn.LayerNorm(w), nn.SiLU())


class Mix(nn.Module):
    def __init__(self, w, d):
        super().__init__()
        self.d = d
        self.learn = nn.Sequential(block(3 * w, w * 2), nn.Linear(w * 2, w))

    def forward(self, x):
        p = past(x, self.d)
        return x + self.learn(torch.cat([x, p, x - p], -1)) * 0.55


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.index = index
        self.lookback = (0, 2, 3)[index]
        self.scene = nn.Sequential(block(40 * 12, 224), block(224, 128), nn.Linear(128, 64))
        self.base = nn.Sequential(block(120, 128), nn.Linear(128, 39))
        self.cell = nn.Sequential(block(12 + 12 + 64 + 2, 80), block(80, 48))
        self.short = nn.Sequential(
            block(48 if index == 0 else 48 * 3, 64), nn.Linear(64, 32), nn.SiLU()
        )
        self.optics = nn.Linear(32, 5)
        self.temporalIn = block(13 * 5 + (0 if index == 0 else 48), 160)
        self.temporal = nn.Sequential(
            *(
                Mix(160, d)
                for d in [(1, 2, 4, 8, 12, 16), (1, 2, 4, 6, 10, 14), (1, 2, 3, 7, 11, 18)][index]
            )
        )
        self.timer = nn.Sequential(block(160, 96), nn.Linear(96, 5))
        angle = torch.arange(8) * torch.pi / 4
        ring = torch.stack((angle.cos(), angle.sin()), 1)
        self.register_buffer("uv", torch.cat([torch.zeros(1, 2), ring[::2] * 0.525, ring], 0))
        self.register_buffer("prior", torch.tensor([168.0, 104.0, 81.0]))

    def restore(self, pixels, ref):
        # Entradas RGB de 0 a 255. No se entregan ni el tiempo de retirada ni las etiquetas.
        x = pixels / 255.0
        r = ref[:, None] / 255.0
        raw = x - r
        change = torch.log(x + 0.035) - torch.log(r + 0.035)
        color = change - change.mean(-1, keepdim=True)
        linear = x.pow(2.2) - r.pow(2.2)
        if self.index == 1:
            # Eliminar la componente aditiva neutra común a los tres canales.
            diff = linear - linear.mean(-1, keepdim=True)
        elif self.index == 2:
            # Referencia cromática espacial independiente sobre la falange.
            diff = color - color[:, :, 21:36].mean(2, keepdim=True)
        else:
            diff = linear
        u = torch.cat([(x - 0.5) * 3, raw * 8, color * 15, diff * 10], -1).clamp(-6, 6)
        b, t = u.shape[:2]
        context = self.scene(u.flatten(2))[:, :, None].expand(-1, -1, K, -1)
        # Los centros externos usan la referencia de su radio y los interiores el promedio del anillo.
        ring = u[:, :, 13:21]
        around = torch.cat([ring.mean(2, keepdim=True), ring[:, :, ::2], ring], 2)
        pts = self.uv[None, None].expand(b, t, -1, -1)
        v = self.cell(torch.cat([u[:, :, :K], around, context, pts], -1))
        if self.lookback:
            v = torch.cat((v, past(v, 1), past(v, self.lookback)), dim=-1)
        z = self.optics(self.short(v))
        base = self.prior + 24.0 * self.base((ref.flatten(1) - 128.0) / 60.0).reshape(b, 1, 13, 3)
        delta = z[..., :3] * 20.0
        remain = z[..., 3]
        noise = F.softplus(z[..., 4]) + 0.025
        return base, delta, remain, noise, u

    def forward(self, pixels, ref):
        base, delta, d, noise, u = self.restore(pixels, ref)
        # Ningún error de clasificación, tiempo o demora modifica el reconstructor.
        z = torch.cat((delta / 12.0, d[..., None] * 2.0, noise[..., None]), -1).flatten(2).detach()
        if self.index:
            region = torch.cat(
                [u[:, :, a:b].mean(2) for a, b in ((0, 5), (5, 13), (13, 21), (21, 36))], -1
            )
            z = torch.cat((z, region), -1)
        q = self.timer(self.temporal(self.temporalIn(z)))
        return base, delta, d, noise, q


def decoded(outputs):
    base, delta, d, noise, q = outputs
    return (
        base,
        delta,
        d,
        noise,
        torch.stack(
            (
                q[..., 0].sigmoid(),
                5.0 + 3.0 * q[..., 1],
                3.0 * q[..., 2],
                q[..., 3],
                q[..., 4].sigmoid(),
            ),
            -1,
        ),
    )


def loss(net, pix, ref, clean, zone, global_):
    base, delta, d, noise, q = net(pix, ref)
    valid, t, total, cross, goal, release = global_.unbind(-1)
    pre = (t < -2.15) * valid
    after = (t >= release) * valid
    late = after * (t >= 5.0)
    observed = zone[..., 0]
    measure = (after * 1.0 + pre)[..., None] * observed
    y = clean - clean[:, :1]
    location = zone[..., 1] * (t >= 0.0)[..., None]

    def avg(s, w):
        return (s * w).sum() / w.expand_as(s).sum().clamp_min(1.0)

    def smooth(v, b=0.1):
        return F.smooth_l1_loss(v, torch.zeros_like(v), beta=b, reduction="none")

    def ce(u, v):
        return F.binary_cross_entropy_with_logits(u, v, reduction="none")

    wb = avg(smooth((base - clean[:, :1]) / 18.0), valid[:, :1, None, None])
    err = (delta - y) / 12.0
    scale = measure * (1.0 + late[..., None] * 1.45)
    optical = avg(smooth(err, 0.06).mean(-1), scale)
    # Escala de error absoluto estimada, sin degradar RGB para favorecer la confianza.
    unc = avg(smooth(noise - err.abs().mean(-1).detach(), 0.05), scale)
    fraction = avg(smooth(d - location, 0.045), scale)

    # El último par repite el primero con otra óptica.
    def families(a):
        return a.unflatten(0, (-1, 8))

    pol = families(delta)
    support = families(measure)
    repeat = avg(smooth((pol[:, :2] - pol[:, 6:]) / 12.0).mean(-1), support[:, :2] * support[:, 6:])
    # Hacer sensible la corrección al cambio de absorción frente al control nulo de la misma mano.
    e = families(err)
    diff = avg(smooth(e[:, [0, 2]] - e[:, 4:5], 0.04).mean(-1), support[:, [0, 2]] * support[:, 4:5])
    threshold = avg(ce(q[..., 0], cross), after * (0.12 + late + cross))
    ok = after * cross * (goal > 0.0)
    t90 = avg(smooth(5.0 + 3.0 * q[..., 1] - goal, 0.25), ok)
    elapsed = avg(smooth(3.0 * q[..., 2] - (t - goal), 0.25), ok)
    deficit = avg(smooth(q[..., 3] - total, 0.03), after * (1.0 + late))
    present = avg(ce(q[..., 4], (total > 0.0).float()), after)
    # Gemelos indistinguibles hasta la detención. Pedir separación solo una vez haya evidencia.
    logits = families(q[..., 0])
    use = families(ok * (t > goal + 0.5))[:, [0, 2, 6]] * families(after)[:, [1, 3, 7]]
    rank = avg(F.softplus(1.0 - logits[:, [0, 2, 6]] + logits[:, [1, 3, 7]]), use)
    photo = 0.65 * wb + 3.8 * optical + 0.55 * unc + 1.15 * fraction + 0.48 * repeat + 0.7 * diff
    time = threshold + 0.29 * t90 + 0.22 * elapsed + 1.85 * deficit + 0.18 * present + 0.22 * rank
    return photo + time
