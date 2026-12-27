"""Tres familias temporales y once configuraciones de señal. La red no recibe su compañero."""

import torch
from torch import nn
from torch.nn import functional as F

K = 13
FAMILIES = ("recurrente", "dilatada", "atencion")
VIEWS = (
    "cromatica",
    "espacial",
    "proyeccion",
    "textura",
    "anillo",
    "velocidad",
    "falange",
    "RGB",
    "densidad",
    "mixta",
    "robusta",
)


def dense(a, b):
    return nn.Sequential(nn.Linear(a, b), nn.LayerNorm(b), nn.SiLU())


def lag(x, k):
    return torch.cat((x[:, :1].expand(-1, k, -1, -1), x[:, :-k]), 1)


def features(x, view):
    # Solo ventanas observadas. Nada del simulador o del pronóstico previo.
    c, r, s, b, ref = x[..., :15].chunk(5, -1)
    cc = c - s
    local = c - r
    if view == 3:
        cc = b - s
    elif view == 4:
        cc = local
    elif view == 6:
        cc = c - 0.5 * s
    elif view == 8:
        cc = 150 * torch.log1p((cc / (ref + 26)).clamp_min(-0.94))
    elif view == 10:
        med = cc.median(dim=2, keepdim=True).values
        cc = med + (cc - med).clamp(-4, 4)
    # Proyectar sobre la excursión inicial observada de cada zona.
    init = cc[:, :5].mean(1, keepdim=True)
    den = init.square().sum(-1, keepdim=True) + 32
    proj = (init * cc).sum(-1, keepdim=True) / den
    residual = cc - proj * init
    cen = cc[:, :, :5].mean(2, keepdim=True)
    chrom = cc[..., 1:] - cc[..., :1]
    d = (1, 2, 4)[view % 3]
    extra = (
        chrom * 1.5,
        cc - cen,
        12 * proj.expand_as(cc),
        c - b,
        local,
        cc - lag(cc, 1),
        s,
        c,
        chrom * 1.5,
        r - s,
        residual,
    )[view]
    # Un canal incompatible se completa conservando la escala.
    if extra.size(-1) == 2:
        extra = torch.cat((extra, extra[..., :1] - extra[..., 1:]), -1)
    geom = torch.cat(
        (x[..., 15:16] * 2 - 0.5, x[..., 16:17] / 5, x[..., 17:18] - 0.5), -1
    )
    return torch.cat(
        [
            cc / 14,
            local / 12,
            s / 9,
            (ref - 120) / 74,
            init.expand_as(cc) / 14,
            residual / 8,
            (cc - lag(cc, d)) / 5,
            (cc - cen) / 6,
            extra / 8,
            chrom / 11,
            geom,
            proj,
            (proj - lag(proj, d)) * 3,
        ],
        -1,
    ).clamp(-6, 6)


class Dilated(nn.Module):
    def __init__(self, n):
        super().__init__()
        self.layers = nn.ModuleList(
            [
                nn.Sequential(
                    nn.Conv1d(n, n, 3, padding=k, dilation=k),
                    nn.SiLU(),
                    nn.Dropout(0.12),
                    nn.Conv1d(n, n, 1),
                )
                for k in (1, 2, 4, 8)
            ]
        )
        self.norms = nn.ModuleList([nn.LayerNorm(n) for _ in self.layers])

    def forward(self, x):
        for f, n in zip(self.layers, self.norms):
            x = n(x + f(x.transpose(1, 2)).transpose(1, 2))
        return x


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        if index not in range(33):
            raise ValueError(index)
        self.family = index % 3
        self.view = index // 3
        n = 64
        self.spatial = self.view in (0, 3, 5, 8, 9, 10)
        self.full = self.view in (0, 3, 5, 7, 9)
        self.cell = nn.Sequential(
            dense(40 if self.full else 34, 48), nn.Dropout(0.08), dense(48, 32)
        )
        if self.spatial:
            self.zone = nn.Parameter(torch.randn(1, 1, 13, 32) * 0.035)
            self.paths = nn.Sequential(
                nn.Conv1d(32, 32, 5), nn.SiLU(), nn.Conv1d(32, 32, 1)
            )
        self.scatter = nn.Linear(32, 2)
        self.frame = dense(4 * 32 + 2, n)
        u = torch.linspace(-1, 1, 38)
        self.register_buffer(
            "pos", torch.stack([u, u**2, torch.sin(u * 3), torch.cos(u * 3)], -1)
        )
        self.stamp = nn.Linear(4, n)
        if self.family == 0:
            self.sequence = nn.GRU(n, n, 2, batch_first=True, dropout=0.16)
        elif self.family == 1:
            self.sequence = Dilated(n)
        else:
            self.sequence = nn.Sequential(
                *(
                    nn.TransformerEncoderLayer(
                        n,
                        4,
                        n * 2,
                        0.12,
                        batch_first=True,
                        activation="gelu",
                        norm_first=True,
                    )
                    for _ in range(2)
                ),
                nn.LayerNorm(n),
            )
        self.trace = nn.Linear(n, 3)
        self.read = nn.Sequential(
            dense(n * 7, 144), nn.Dropout(0.22), dense(144, 72), nn.Linear(72, 7)
        )

    def forward(self, x):
        y = features(x, self.view)
        if self.full:
            detail = torch.cat(
                [
                    x[..., 18:20] / 20,
                    x[..., 20:21] / 9,
                    x[..., 21:22] * 2,
                    x[..., 22:23] * 12,
                    x[..., 23:24],
                ],
                -1,
            )
            y = torch.cat([y, detail.clamp(-5, 5)], -1)
        z = self.cell(y)
        if self.spatial:
            # Preservar la identidad de cada región durante su evolución antes de combinarla.
            z = z + self.zone
            a = z.permute(0, 2, 3, 1).flatten(0, 1)
            b = self.paths(F.pad(a, (4, 0)))
            z = z + b.reshape(x.size(0), 13, 32, 38).permute(0, 3, 1, 2)
        loc = self.scatter(z)
        w = loc[..., 1:].softmax(2)
        # Separar centro, corona y regiones más informativas sin fijar su fiabilidad.
        f = self.frame(
            torch.cat(
                (
                    z[:, :, :5].mean(2),
                    z[:, :, 5:].mean(2),
                    z.std(2, correction=0),
                    (w * z).sum(2),
                    loc.mean(2),
                ),
                -1,
            )
        )
        h = self.sequence(f + self.stamp(self.pos) * 0.25)
        if self.family == 0:
            h = h[0]
        trace = self.trace(h)
        out = self.read(
            torch.cat(
                [
                    h[:, i:j].mean(1)
                    for i, j in (
                        (0, 6),
                        (6, 16),
                        (16, 22),
                        (22, 26),
                        (26, 31),
                        (31, 35),
                        (35, 38),
                    )
                ],
                -1,
            )
        )
        direct = 7.5 + 1.35 * out[:, 1]
        # Segundo reloj: distribución en la posición de cruce, observada en la secuencia.
        score = trace[:, 18:, 2]
        grid = 0.5 + torch.arange(18, 38, device=x.device, dtype=x.dtype) * 0.25
        prob = score.softmax(-1)
        clock = (prob * grid).sum(1)
        width = ((prob * (grid - clock[:, None]).square()).sum(1) + 1e-4).sqrt()
        return (
            torch.stack(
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
            ),
            trace,
            loc[..., 0],
            score,
        )


def loss(net, x, label, truth):
    a, trace, loc, score = net(x)
    valid, yes, cross, changing, _ = label.unbind(1)
    z, direct, clock, end, low, scale, width, unc, delta = a.unbind(1)

    def avg(v, w=valid):
        return (v * w).sum() / w.sum().clamp_min(1.0)

    def huber(x, y, beta=0.25):
        return F.smooth_l1_loss(x, y, beta=beta, reduction="none")

    # Dos positivos y sus correspondientes paradas. Los últimos dos son variantes o controles.
    v = valid.view(-1, 6)
    rank = z.view(-1, 6)
    gap = rank[:, [0, 2]] - rank[:, [1, 3]]
    pairs = v[:, [0, 2]] * v[:, [1, 3]]
    paired = avg(F.softplus(0.55 - gap), pairs)
    same = v[:, [0, 2]] * v[:, 4:] * yes.reshape(-1, 6)[:, 4:]

    def match(x):
        u = x.reshape(-1, 6)
        return avg(huber(u[:, [0, 2]], u[:, 4:]), same)

    consistency = match(direct) + 0.65 * match(clock) + 0.11 * match(z)
    event = avg(F.binary_cross_entropy_with_logits(z, yes, reduction="none"))
    # Reconstruir la posición de cruce y su dispersión, incluso si cae entre ventanas.
    grid = 0.5 + torch.arange(18, 38, device=x.device) * 0.25
    target = (-0.5 * ((grid - cross[:, None]) / 0.28) ** 2).softmax(1)
    dist = -(target * score.log_softmax(1)).sum(1)
    timed = avg(
        huber(direct, cross)
        + 0.30 * huber(clock, cross)
        + 0.28 * dist
        + 0.2 * huber(unc, (direct - cross).detach().abs()),
        valid * yes,
    )
    d = truth[:, :, 13]
    tail = d[:, -3:].mean(1)
    level = avg(
        huber(end, tail, 0.025)
        + 0.6 * huber(low, d.amin(1), 0.025)
        + 0.2 * huber(scale, (tail - end).detach().abs(), 0.025)
    )
    # Evolución local, déficit absoluto y progreso tardío desde los 6 segundos.
    traj = avg(
        (
            (0.28 * trace[..., 0] - d).abs() / (0.12 + d.abs())
            + 0.42 * (0.13 * trace[..., 1] - (d[:, 22:23] - d)).abs() / (0.1 + d.abs())
        ).mean(1)
    )
    local = avg(
        ((0.3 * loc - truth[..., :13]).abs() / (0.15 + truth[..., :13].abs())).mean(
            (1, 2)
        )
    )
    motion = avg(huber(delta, 8 * (d[:, 22] - tail)), valid * changing)
    variant = net.view % 3
    return (
        event
        + (0.55, 0.95, 0.70)[variant] * paired
        + (0.86, 0.55, 1.35)[variant] * timed
        + (0.35, 0.18, 0.6)[variant] * consistency
        + 7 * level
        + 0.42 * traj
        + 0.23 * local
        + 0.18 * motion
    )
