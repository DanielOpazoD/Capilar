"""Reloj por prefijo y separación óptica supervisada en duplicados sintéticos."""

import torch
from torch import nn
from torch.nn import functional as F


def lag(x, k):
    return torch.cat([x[:, :1].expand(-1, k, -1, -1), x[:, :-k]], 1)


def differential(x):
    rgb = x[:, 1:, :, :3] - x[:, :1, :, :3]
    ref = 0.3 * rgb[:, :, 13:14] + 0.7 * rgb[:, :, 14:]
    return rgb[:, :, :13] - ref


def channels(x):
    d = differential(x)
    log = torch.log(x[..., :3].clamp_min(0) + 8.0)
    od = differential(log)
    raw = x[:, 1:, :, :3] - x[:, :1, :, :3]
    spread = (raw[:, :, 13:14] - raw[:, :, 14:]).expand_as(d)
    return torch.cat(
        [
            d / 10,
            od * 10,
            spread / 10,
            (d - lag(d, 1)) / 4,
            (d - lag(d, 4)) / 6,
            d[:, :1].expand_as(d) / 14,
            x[:, 1:, :13, 3:],
            x[:, :1, :13, 1:2].expand_as(d[..., 1:2]) / 150,
        ],
        -1,
    ).clamp(-7, 7)


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        self.optical = self.family % 2 == 1
        self.rivals = self.family >= 2
        self.k = 13
        self.register_buffer("grid", 0.5 + torch.arange(38) * 0.25)
        self.register_buffer(
            "radius", torch.tensor([0] + [0.5] * 4 + [1.0] * 8).view(1, 1, 13, 1)
        )
        self.patch = nn.Sequential(
            nn.Linear(21, 36), nn.SiLU(), nn.Linear(36, 24), nn.LayerNorm(24)
        )
        self.context = nn.GRU(24, 40, batch_first=True)
        self.light = nn.Sequential(nn.Linear(64, 32), nn.SiLU(), nn.Linear(32, 7))
        self.weight = nn.Linear(24, 1)
        self.history = nn.GRU(55, 72, batch_first=True)
        self.decoder = nn.Sequential(nn.Linear(72, 48), nn.SiLU(), nn.Linear(48, 9))

    def forward(self, x):
        # Todas las medias espaciales son de la ventana actual.
        f = channels(x)
        h = self.patch(torch.cat([f, self.radius.expand(len(x), 38, -1, -1)], -1))
        c = self.context(h.mean(2))[0]
        l = self.light(torch.cat([h, c[:, :, None, :].expand(-1, -1, 13, -1)], -1))
        baseline = 5 * l[..., :3]
        scale = 0.35 + F.softplus(l[..., 3:4]) * 2
        artifact = 6 * l[..., 4:]
        if self.optical:
            clean = differential(x) - baseline - artifact
            penalty = scale + artifact.abs().mean(3, keepdim=True)
        else:
            clean = differential(x)
            penalty = torch.zeros_like(scale)
        w = (self.weight(h) - 0.15 * penalty).softmax(2)
        a = (w * h).sum(2)
        u = (w * clean).sum(2)
        v = (w * (clean - u[:, :, None]).abs()).sum(2)
        rnn = torch.cat(
            [
                a,
                h.mean(2),
                u / 8,
                v / 6,
                self.grid[None, :, None].expand(len(x), -1, 1) / 10,
            ],
            2,
        )
        z = self.decoder(self.history(rnn)[0])
        # Logits de estado, fecha local relativa, déficit, escala y probabilidad de cruce acumulada.
        out = torch.cat(
            [
                z[:, :, :5],
                (0.125 + 0.375 * z[:, :, 5:6].sigmoid()),
                z[:, :, 6:7],
                0.012 + 0.08 * F.softplus(z[:, :, 7:8]),
                z[:, :, 8:9],
            ],
            -1,
        )
        return out, baseline, scale, artifact


def draw(data, batch):
    x, y = data
    i = torch.randint(0, 720, (batch // 10, 1), device=x.device)
    j = torch.randint(720, 840, i.shape, device=x.device)
    choice = torch.where(torch.rand(i.shape, device=x.device) < 0.33, j, i)
    idx = (choice * 10 + torch.arange(10, device=x.device)).flatten()
    return x[idx], y[idx]


def distort(x):
    # La posición temporal del pulso no depende de la etiqueta.
    def rand(n=1):
        return torch.rand(len(x) // 10, 1, 1, n, device=x.device).repeat_interleave(
            10, 0
        )

    gain = 0.90 + rand(3) * 0.2
    rgb = (x[..., :3] * gain).clamp(0, 255)
    base = torch.cat([rgb, x[..., 3:]], -1)
    t = torch.arange(38, device=x.device)[None, :, None, None] * 0.25 + 0.5
    pulse = (
        (1 - ((t - 1.0 - 8 * rand()) / (0.25 + rand() * 1.4)).abs())
        .clamp_min(0)
        .square()
    )
    hue = torch.where(
        rand() < 0.5,
        torch.tensor([1.0, 0.94, 0.83], device=x.device),
        torch.tensor([0.1, -1.0, -0.52], device=x.device),
    )
    pattern = torch.rand(len(x) // 10, 1, 13, 1, device=x.device).repeat_interleave(
        10, 0
    )
    effect = pulse * hue * (0.3 + 0.7 * pattern) * rand() * 18 * (rand() < 0.55)
    changed = base.clone()
    changed[:, 1:, :13, :3] = (rgb[:, 1:, :13] + effect).clamp(0, 255)
    return base, changed


def loss(m, x, label):
    valid, event, t = label[:, :3].unbind(1)
    d = label[:, 3:]
    measured = (d[:, 0] > -8).float() * valid
    base, view = distort(x) if m.training else (x, x)
    pred, rest, sigma, art = m(view)
    slot = torch.arange(len(x), device=x.device) % 10
    start = torch.arange(len(x), device=x.device) - slot
    elapsed = m.grid[None] + 0.125 - t[:, None]
    passed = (elapsed >= 0) * event[:, None]
    recent = (elapsed >= 0.125) & (elapsed <= 0.5) & (event[:, None] > 0)
    # El estado pendiente incluye los activos aún por debajo del umbral.
    state = torch.zeros_like(elapsed, dtype=torch.long)
    stop = (event == 0) & ((slot == 1) | (slot == 3) | (slot >= 8))
    state = torch.where(stop[:, None], 3, state)
    state = torch.where(((event == 0) & (slot == 4))[:, None], 4, state)
    state = torch.where(passed > 0, 2, state)
    state = torch.where(recent, 1, state)
    logits = pred[:, :, :5]
    bce = F.binary_cross_entropy_with_logits(pred[:, :, 8], passed, reduction="none")
    reg = F.smooth_l1_loss(pred[:, :, 5], elapsed, beta=0.12, reduction="none")
    if m.rivals:
        ce = F.cross_entropy(logits.transpose(1, 2), state, reduction="none")
    else:
        margin = logits[:, :, 1] - torch.logsumexp(logits[:, :, [0, 2, 3, 4]], -1)
        ce = F.binary_cross_entropy_with_logits(
            margin, recent.float(), reduction="none"
        )
    per = (ce * (1 + 6 * recent.float()) + 0.7 * bce + 15 * recent.float() * reg).mean(
        1
    )
    if m.optical:
        # Misma escena sin déficit. Solo se usa como objetivo del entrenamiento.
        ref = start + 4
        target = differential(base)[ref]
        error = (rest - target).abs().mean(3, keepdim=True)
        nll = (error / sigma + torch.log(sigma)).mean((1, 2, 3))
        source = torch.where((slot >= 8) & (measured > 0), start + 3, start + slot)
        delta = differential(view) - differential(base)[source]
        l_art = F.smooth_l1_loss(art, delta, reduction="none").mean((1, 2, 3))
        scale = pred[:, :, 7]
        l_d = ((pred[:, :, 6] - d).abs() / scale + torch.log(scale)).mean(1)
        per = (
            per
            + 0.18 * nll * measured * valid[ref]
            + 0.27 * l_art * valid[source]
            + 0.30 * l_d * measured
        )
    if m.rivals:
        # Penalizar evidencia en negativos sin exigir ordenar dos prefijos iguales.
        activity = pred[:, :, 8]
        anchor = start + 3
        paired = ((slot == 8) | (slot == 9)).float() * valid[anchor]
        stable = F.smooth_l1_loss(activity, activity[anchor], reduction="none").mean(1)
        per = per + 0.22 * stable * paired
    return (per * valid).sum() / valid.sum().clamp_min(1)
