"""Dos tareas distintas. Reconstruir la respuesta del tejido y decidir si se observó el cruce."""

import torch
from red73 import FAMILIES, VIEWS, K, dense, features, lag
from red73 import Net as Encoder
from torch import nn
from torch.nn import functional as F

__all__ = ["K", "FAMILIES", "VIEWS", "Net", "loss"]


def signals(x, view):
    # El blanqueamiento inicial de una zona débil se regulariza hacia el de su vecindad.
    core, ring, shaft, plain, rest = x[..., :15].chunk(5, -1)
    c = core - shaft
    if view in (1, 4, 10):
        c = c - 0.35 * (ring - shaft)
    if view in (2, 6, 9):
        c = c - 0.35 * (core - plain)
    if view == 8:
        c = 128 * torch.log1p((c / (rest + 24)).clamp_min(-0.95))
    initial = c[:, :1]
    pooled = initial.mean(2, keepdim=True)
    reliability = initial.square().sum(-1, keepdim=True) / (
        initial.square().sum(-1, keepdim=True) + 100.0
    )
    axis = reliability * initial + (1 - reliability) * pooled
    noise = (core - plain).abs().mean(-1, keepdim=True)
    support = (x[..., 23:24].clamp(0, 1) + 0.05) / (1 + noise / 2)
    # Promedio causal de tres muestras. La toma actual siempre aporta al menos un voto.
    weight = support + 0.2
    smooth = (weight * c + lag(weight * c, 1) + lag(weight * c, 2)) / (
        weight + lag(weight, 1) + lag(weight, 2)
    )
    proj = (c * axis).sum(-1, keepdim=True) / (
        axis.square().sum(-1, keepdim=True) + 12.0
    )
    denoised = (smooth * axis).sum(-1, keepdim=True) / (
        axis.square().sum(-1, keepdim=True) + 12.0
    )
    spread = (c - proj * axis) / 6
    center = (denoised * weight).sum(2, keepdim=True) / weight.sum(2, keepdim=True)
    return torch.cat(
        [
            proj,
            denoised,
            denoised - center,
            proj - lag(proj, 2),
            support,
            reliability.expand_as(support),
            spread,
            smooth / 12,
        ],
        -1,
    ).clamp(-5, 5)


class Net(Encoder):
    def __init__(self, index):
        super().__init__(index)
        self.register_buffer(
            "forbidden", torch.triu(torch.ones(38, 38, dtype=torch.bool), 1)
        )
        if self.family == 1:
            for block in self.sequence.layers:
                block[0].padding = (0,)
        self.reconstruct = nn.Sequential(dense(12, 32), nn.Linear(32, 32))
        self.regional = nn.Linear(32, 3)
        self.capture = nn.Linear(64, 3)
        self.merge = nn.Linear(3, 64)
        self.register_buffer("grid", 0.5 + torch.arange(38) * 0.25)

    def forward(self, x):
        # El extractor histórico usa las primeras cinco ventanas. Rellenar por la izquierda
        # evita que información del segundo 1,50 entre en la ventana del segundo 0,50.
        y = features(torch.cat((x[:, :1].expand(-1, 4, -1, -1), x), 1), self.view)[
            :, 4:
        ]
        if self.full:
            detail = torch.cat(
                (
                    x[..., 18:20] / 20,
                    x[..., 20:21] / 9,
                    x[..., 21:22] * 2,
                    x[..., 22:23] * 12,
                    x[..., 23:24],
                ),
                -1,
            )
            y = torch.cat((y, detail.clamp(-5, 5)), -1)
        z = self.cell(y) + self.reconstruct(signals(x, self.view))
        if self.spatial:
            z = z + self.zone
            b = self.paths(F.pad(z.permute(0, 2, 3, 1).flatten(0, 1), (4, 0)))
            z = z + b.reshape(x.size(0), 13, 32, 38).permute(0, 3, 1, 2)
        aux = self.regional(z)
        # Predicción espacial de color, déficit y fiabilidad antes del modelo temporal.
        loc = self.scatter(z)
        w = (loc[..., 1:] - aux[..., 2:].abs()).softmax(2)
        pooled = torch.cat(
            [
                z[:, :, :5].mean(2),
                z[:, :, 5:].mean(2),
                z.std(2, correction=0),
                (w * z).sum(2),
                loc.mean(2),
            ],
            -1,
        )
        f = self.frame(pooled) + self.merge((w * aux).sum(2))
        h = f + self.stamp(self.pos) * 0.25
        if self.family == 0:
            h = self.sequence(h)[0]
        elif self.family == 1:
            for step, ln in zip(self.sequence.layers, self.sequence.norms, strict=True):
                a = F.pad(h.transpose(1, 2), (2 * step[0].dilation[0], 0))
                h = ln(h + step(a).transpose(1, 2))
        else:
            for layer in self.sequence[:-1]:
                h = layer(h, src_mask=self.forbidden)
            h = self.sequence[-1](h)
        trace = self.trace(h)
        progress = self.capture(h)
        score = trace[:, :, 2]
        prob = score.softmax(1)
        clock = (prob * self.grid).sum(1)
        width = ((prob * (self.grid - clock[:, None]).square()).sum(1) + 1e-5).sqrt()
        # Se consideran también las ventanas anteriores a 5 s, sin decidir el rango por el primer reloj.
        summary = torch.cat(
            [
                h[:, i:j].mean(1)
                for i, j in ((0, 4), (4, 10), (10, 17), (17, 25), (25, 32), (32, 38))
            ]
            + [(prob[..., None] * h).sum(1)],
            -1,
        )
        out = self.read(summary)
        direct = 5.7 + 2.4 * out[:, 1]
        values = torch.stack(
            [
                out[:, 0],
                direct,
                clock,
                0.08 + 0.08 * out[:, 2],
                0.08 + 0.08 * out[:, 3],
                0.08 * F.softplus(out[:, 4]),
                width,
                F.softplus(out[:, 5]),
                out[:, 6],
            ],
            1,
        )
        # Supervivencia discreta, con una masa explícita para que aún no haya cruce.
        hazard = progress[..., 2] - 3.6
        logsurvival = F.logsigmoid(-hazard).cumsum(1)
        return (
            values,
            torch.cat((trace, progress, logsurvival[..., None]), -1),
            aux,
            score,
        )


def loss(net, x, label, truth):
    y, traj, local, score = net(x)
    valid, yes, time, changing, _ = label.unbind(1)
    vote, t, clock, tail, low, scale, _, error, speed = y.unbind(1)
    target = truth[..., 13]
    end = target[:, -3:].mean(1)

    def hub(a, b, beta=0.24):
        return F.smooth_l1_loss(a, b, beta=beta, reduction="none")

    def avg(a, w=valid):
        return (a * w).sum() / w.sum().clamp_min(1.0)

    # Controlar el mayor peso de los ejemplos históricos de recuperación lenta.
    pos = valid * yes * torch.where(time < 6.0, 2.3, 1.0)
    importance = valid * (1 + 0.4 * (time < 6.0))
    event = avg(
        F.binary_cross_entropy_with_logits(vote, yes, reduction="none"), importance
    )
    v = valid.view(-1, 6)
    pairs = v[:, [0, 2]] * v[:, [1, 3]]
    same = v[:, [0, 2]] * v[:, 4:] * yes.view(-1, 6)[:, 4:]

    def difference(a):
        u = a.view(-1, 6)
        return u[:, [0, 2]] - u[:, 4:]

    z = vote.view(-1, 6)
    rank = avg(F.softplus(0.65 - z[:, [0, 2]] + z[:, [1, 3]]), pairs)
    equal = avg(
        hub(difference(t), difference(time))
        + 0.85 * hub(difference(clock), difference(time))
        + 0.12 * hub(difference(vote), torch.zeros_like(same)),
        same,
    )
    dist = (-0.5 * ((net.grid - time[:, None]) / 0.24) ** 2).softmax(1)
    timed = avg(
        hub(t, time)
        + 0.5 * hub(clock, time)
        + 0.27 * (-dist * score.log_softmax(1)).sum(1)
        + 0.24 * hub(error, (time - 0.5 * (t + clock).detach()).abs()),
        pos,
    )
    residual = avg(
        hub(tail, end, 0.025)
        + 0.6 * hub(low, target.amin(1), 0.025)
        + 0.2 * hub(scale, (end - tail).detach().abs(), 0.025)
    )
    signal = avg(
        (
            (0.28 * traj[..., 0] - target).abs() / (0.12 + target.abs())
            + 0.34
            * (0.13 * traj[..., 1] - (target[:, 22:23] - target)).abs()
            / (0.10 + target.abs())
        ).mean(1)
    )
    # Entrenar la reconstrucción usando solo como objetivo el color sin perturbación de cámara.
    d = (local[..., 0] * 0.3 - truth[..., :13]).abs()
    c = (local[..., 1] * 12 - truth[..., 14:27]).abs()
    optical = avg(
        (
            d / (0.12 + truth[..., :13].abs())
            + c / (4 + truth[..., 14:27].abs())
            + 0.2 * (local[..., 2].abs() - d.detach()).abs()
        ).mean((1, 2))
    )
    # La respuesta de cruce del prefijo depende del primer T90, aunque después cambie el color.
    reached = yes[:, None] * (net.grid >= time[:, None])
    state = avg(
        F.binary_cross_entropy_with_logits(
            traj[..., 3], reached, reduction="none"
        ).mean(1)
        + 0.15 * hub(traj[..., 4] * 12, truth[..., 27], 1.0).mean(1)
    )
    # Los negativos permanecen en riesgo hasta la última ventana observada.
    # El peso de cada prefijo no depende de la presencia de rebote.
    k = ((time[:, None] - net.grid).abs()).argmin(1)
    event_mask = F.one_hot(k, 38).float() * yes[:, None]
    risk = 1 - event_mask.cumsum(1) + event_mask
    hazard_loss = F.binary_cross_entropy_with_logits(
        traj[..., 5] - 3.6, event_mask, reduction="none"
    )
    survival = avg((risk * hazard_loss).sum(1))
    motion = avg(hub(speed, 8 * (target[:, 22] - end)), valid * changing)
    j = net.view % 3
    return (
        event
        + (0.5, 0.95, 0.7)[j] * rank
        + (0.9, 0.65, 1.3)[j] * timed
        + (0.4, 0.25, 0.7)[j] * equal
        + 6 * residual
        + 0.38 * signal
        + 0.27 * optical
        + 0.3 * state
        + 0.15 * motion
        + 0.21 * survival
    )
