"""Pronosticar la cola con prefijos, distinguir la detención y localizar el T90."""

import torch
from torch import nn
import torch.nn.functional as F


def draw(x, y, n):
    i = torch.randint(len(x), (n // 3,), device=x.device)
    take = torch.cat([i, y[i, 4].long(), y[i, 3].long()])
    # Residuo observado entre dos versiones que solo difieren en la perturbación.
    # No se usa un índice de tiempo de cruce para aplicarla a una toma ajena.
    pool = torch.randint(len(y), (n // 3, 24), device=x.device)
    valid = (y[pool, 2] >= 4) & (y[pool, 3] != pool)
    ref = pool.gather(1, valid.float().argmax(1, keepdim=True)).flatten()
    delta = (x[ref] - x[y[ref, 3].long()]) * valid.any(1)[:, None, None]
    scale = torch.rand((len(i), 1, 1), device=x.device) * 0.9 + 0.35
    clean = x[take]
    return torch.cat([clean[: 2 * len(i)], clean[2 * len(i) :] + scale * delta]), y[
        take
    ]


class Left(nn.Module):
    def __init__(self, w, d):
        super().__init__()
        self.norm = nn.LayerNorm(w)
        self.left = 2 * d
        self.conv = nn.Conv1d(w, w, 3, dilation=d)
        self.out = nn.Sequential(nn.SiLU(), nn.Dropout(0.08), nn.Linear(w, w))

    def forward(self, x):
        v = self.norm(x).transpose(1, 2)
        return x + self.out(self.conv(F.pad(v, (self.left, 0))).transpose(1, 2))


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        self.reliability = nn.Sequential(nn.Linear(29, 32), nn.SiLU(), nn.Linear(32, 9))
        # Grafo físico y mezcla adaptativa de iluminación común a las cuatro ramas.
        xy = torch.tensor(
            [
                [0.0, 0.0],
                [0.78, 0.0],
                [0.0, 0.78],
                [-0.78, 0.0],
                [0.0, -0.78],
                [1.49, 0.0],
                [1.054, 1.054],
                [0.0, 1.49],
                [-1.054, 1.054],
                [-1.49, 0.0],
                [-1.054, -1.054],
                [0.0, -1.49],
                [1.054, -1.054],
            ]
        )
        d = torch.cdist(xy, xy)
        w = torch.exp(-d.square() / 1.7) * (d < 1.3) * (d > 0)
        self.register_buffer("weights", w / w.sum(1, keepdim=True))
        self.edge = nn.Sequential(nn.Linear(18, 16), nn.SiLU(), nn.Linear(16, 6))
        self.front = nn.Sequential(
            nn.Linear(95, 96), nn.SiLU(), nn.Linear(96, 64), nn.SiLU()
        )
        self.diffuse = nn.Linear(64, 39)
        self.optics = nn.Sequential(nn.Linear(95, 64), nn.SiLU(), nn.Linear(64, 39))
        self.encoder = nn.Linear(78, 64)
        self.blocks = nn.Sequential(
            *[Left(64, j) for j in (1, 2, 4, 8, 16)], nn.LayerNorm(64)
        )
        self.project = nn.Linear(64, 5)
        self.twins = nn.Linear(64, 78)
        self.interval = nn.Sequential(nn.Linear(64, 32), nn.SiLU(), nn.Linear(32, 4))
        self.scale = nn.Linear(64, 1)
        # En las cuatro ramas se calculan los mismos parámetros.
        self.memory = nn.Linear(64, 39)
        self.local_scale = nn.Linear(64, 39)
        self.time_classes = nn.Linear(64, 38)
        # Estas dos cabezas sólo reciben representación visual, nunca fechas propuestas.
        self.detect = nn.Sequential(nn.Linear(192, 48), nn.SiLU(), nn.Linear(48, 1))
        self.kinetics = nn.Sequential(nn.Linear(64, 24), nn.SiLU(), nn.Linear(24, 2))
        # Corrección retrospectiva por ventana, con igual kernel para cualquier instante.
        self.refine = nn.Sequential(
            nn.Conv1d(64, 32, 7, padding=3, padding_mode="replicate"),
            nn.SiLU(),
            nn.Conv1d(32, 1, 1),
        )
        # Horizontes 0, 0.5, 1, 2 s. El déficit admite hiperemia, sin forzar
        # monotonía temporal. Los cuantiles y los logits ordinales sí se ordenan.
        self.tail = nn.Sequential(nn.Linear(64, 48), nn.SiLU(), nn.Linear(48, 4 * 7))
        self.local_bias = nn.Sequential(nn.Linear(9, 16), nn.SiLU(), nn.Linear(16, 3))

    def forward(self, x):
        # Excluir los 37 descriptores del lector retrospectivo.
        ring, shaft = x[:, :, 178:185], x[:, :, 185:192]
        cells = x[:, :, 192:].unflatten(2, (13, 4))
        refs = torch.cat((ring, shaft), 2)
        # Las cuatro parejas opuestas de la corona estiman gradientes sobre
        # el propio pulpejo. Pueden contener perfusión y no sustituyen al halo.
        signal = cells[:, :, :, :3]
        outer = signal[:, :, 5:]
        opposite = outer[:, :, :4] - outer[:, :, 4:]
        central = signal[:, :, :5].mean(2) - outer.mean(2)
        hints = torch.cat((refs, opposite.flatten(2), central), 2)
        logits = self.reliability(hints).unflatten(2, (3, 3))
        reliability = torch.stack(
            (
                ring[:, :, 6:7] - ring[:, :, 3:6],
                shaft[:, :, 6:7] - shaft[:, :, 3:6],
                torch.zeros_like(ring[:, :, :3]),
            ),
            2,
        )
        weight = (logits + reliability).softmax(2)
        alpha = weight.flatten(2)
        transfer = weight[:, :, 0] * ring[:, :, :3] + weight[:, :, 1] * shaft[:, :, :3]
        relative = cells[:, :, :, :3] - transfer[:, :, None, :]
        chrom = relative[:, :, :, 1:] - relative[:, :, :, :1]
        node = torch.cat((relative, chrom, cells[:, :, :, 3:]), 3)
        # Una máscara suave reduce el peso de zonas de registro débil.
        q = 0.15 + 0.85 * node[:, :, :, 5:6].clamp(0, 1)
        neighbors = (self.weights @ (node * q)) / (self.weights @ q)
        prev = torch.cat([node[:, :1], node[:, :-1]], 1)
        other = torch.cat([neighbors[:, :1], neighbors[:, :-1]], 1)
        # Diferencia de cambios entre cada región y su vecindario en 250 ms.
        speed = node - prev
        lag = speed - (neighbors - other)
        context = self.edge(torch.cat((node, node - neighbors, lag), 3))
        obs = torch.cat((context.flatten(2), refs, x[:, :, 172:175]), 2)
        local = self.front(obs)
        color = self.diffuse(local)
        noise = self.optics(obs)
        # La proyección usa exclusivamente el color inicial, sin acceder al final.
        early = color[:, :1].detach()
        along = (noise * early).sum(2, keepdim=True) / (
            0.02 + early.square().sum(2, keepdim=True)
        )
        hint = (noise - along * early).detach()
        v = self.encoder(torch.cat([color, hint], 2))
        f = self.blocks(v)
        vote, dep, delay, unc, peak = self.project(f).unbind(2)
        axis = x.new_ones(x.shape[:2]).cumsum(1) * 0.25 + 0.25
        date = axis - F.softplus(delay) + 0.125
        # Pronóstico emitido dos ventanas antes. Ambos estados comparten el mismo
        # residuo óptico. Nunca se suministra el vídeo gemelo al lector.
        future = self.twins(f)
        forecast = F.pad(future[:, :-2], (0, 0, 2, 0))
        active, stop = forecast.chunk(2, 2)
        sigma = 0.035 + 0.25 * self.scale(f).sigmoid()
        obs = relative.flatten(2) * 0.85
        e_active = (obs - noise - active).abs().mean(2, keepdim=True)
        e_stop = (obs - noise - stop).abs().mean(2, keepdim=True)
        evidence = ((e_stop - e_active) / sigma).squeeze(2).clamp(-4, 4)
        odds = F.avg_pool1d(F.pad(evidence[:, None], (2, 0)), 3, 1).squeeze(1)
        vote = vote + odds
        bounds = self.interval(f)
        # Cuantiles de error absoluto ordenados y logits de dos tolerancias.
        levels = F.softplus(bounds[:, :, :2]).cumsum(2)
        # RGB en unidades de 16 niveles. Corrección ligada al instante y al tejido
        # que expresa el cambio actual respecto a la imagen previa al contacto.
        base = color.unflatten(2, (13, 3))
        spatial = self.local_bias(
            torch.cat((base, relative, neighbors[:, :, :, :3]), 3)
        ).flatten(2)
        zonal = color + spatial + self.memory(f)
        width = 0.012 + F.softplus(self.local_scale(f) - 2.5)
        # La única entrada del detector es el resumen de los estados de la señal.
        exists = self.detect(
            torch.cat([f[:, -1], f[:, -5:].mean(1), f.mean(1)], 1)
        ).squeeze(1)
        kinetics = self.kinetics(f)
        retrospective = self.refine(f.transpose(1, 2)).squeeze(1)
        temporal = self.time_classes(f[:, -1]) + retrospective
        # Distribución conjunta factorizada. Sumar las 38 primeras clases da sigmoid(exists).
        distribution = torch.cat(
            [
                temporal.log_softmax(1) + F.logsigmoid(exists[:, None]),
                F.logsigmoid(-exists[:, None]),
            ],
            1,
        )
        tail = self.tail(f).unflatten(2, (4, 7))
        median = tail[:, :, :, 0]
        down, up = F.softplus(tail[:, :, :, 1:3] - 2.8).unbind(-1)
        quantiles = torch.stack((median - down, median, median + up), -1)
        thresholds = tail[:, :, :, 3:4] - F.pad(
            F.softplus(tail[:, :, :, 4:]).cumsum(-1), (1, 0)
        )
        return (
            vote,
            dep.sigmoid(),
            color,
            date,
            F.softplus(unc),
            peak,
            noise,
            odds,
            future,
            sigma,
            levels,
            bounds[:, :, 2:],
            obs,
            alpha,
            zonal,
            width,
            distribution,
            exists,
            kinetics,
            retrospective,
            quantiles,
            thresholds,
        )


def intervention(x, robust):
    # Mismas etiquetas. Añadir una deriva cromática solo a una referencia
    # o quitar contraste a un canal en todas las regiones. Sin elegir por T90.
    n = len(x)
    u = torch.rand(n, 1, 1, device=x.device)
    center = torch.rand_like(u) * 32 + 2
    phase = torch.arange(38, device=x.device)[None, :, None] - center
    slope = (phase / (torch.rand_like(u) * 4 + 0.6)).sigmoid()
    change = slope * torch.randn(n, 1, 3, device=x.device) * 0.55
    band = torch.randint(3, (n, 1, 1), device=x.device)
    mask = (band == torch.arange(3, device=x.device)[None, None, :]) & (u > 0.75)
    gain = torch.where(mask, torch.rand_like(u) * 0.25, 1.0)
    y = x.clone()
    for start, choose in [(178, u < 0.18), (185, (u >= 0.18) & (u < 0.36))]:
        y[:, :, start : start + 3] = (
            x[:, :, start : start + 3] + change * choose
        ) * gain
        y[:, :, start + 3 : start + 6] = x[:, :, start + 3 : start + 6] * gain
    cells = y[:, :, 192:].unflatten(2, (13, 4))
    cells[:, :, :, :3] = cells[:, :, :, :3] * gain[:, :, None, :]
    # Perturbación adicional en densidad logarítmica aplicada a todo el tejido.
    # El sorteo es idéntico en las ramas testigo para emparejar la trayectoria aleatoria.
    drift = (
        (torch.rand_like(u) < 0.36)
        * slope
        * torch.randn(n, 1, 3, device=x.device)
        * 0.095
    )
    cells[:, :, :, :3] = cells[:, :, :, :3] + robust * drift[:, :, None]
    return y


def loss(m, x, y):
    (
        vote,
        d,
        c,
        date,
        unc,
        h,
        noise,
        odds,
        future,
        sigma,
        levels,
        tol,
        baseline,
        alpha,
        zonal,
        width,
        distribution,
        exists,
        kinetics,
        retrospective,
        quantiles,
        thresholds,
    ) = m(intervention(x, m.family % 2) if m.training else x)
    t = y[:, 1:2]
    axis = torch.arange(38, device=x.device) * 0.25 + 0.5
    state = (axis >= t).float() * y[:, :1]
    target = y[:, 6:44]
    clean = y[:, 44:].reshape(len(y), 38, 39)
    near = torch.exp(-16 * (target - 0.1).abs())
    w = 1 + 2 * near
    error = (date - t).abs()
    e = error.detach()[:, :, None]
    delta = e - levels
    tau = x.new_tensor([0.5, 0.8])
    pinball = torch.maximum(tau * delta, (tau - 1) * delta)
    labels = (e < x.new_tensor([0.25, 0.50])).float()
    confidence = F.binary_cross_entropy_with_logits(tol, labels, reduction="none")
    # Promediar por toma para que los cruces tardíos también pesen.
    learn = ((pinball + confidence * 0.45).mean(2) * state).sum(1) / state.sum(1).clamp(
        min=1
    )
    term = F.binary_cross_entropy_with_logits(vote, state, reduction="none")
    term = term * (1 + 1.5 * near)
    time = (
        F.smooth_l1_loss(date, t.expand_as(date), beta=0.25, reduction="none") * state
    ).sum(1) / state.sum(1).clamp(min=1)
    scale = ((unc - error.detach()).abs() * state).mean()
    soft = (-(axis - t).square() / 0.15).softmax(1)
    clock = (-(soft * h.log_softmax(1)).sum(1) * y[:, 0]).mean()
    aux = 0.0
    if m.training:
        a, b, e = vote.chunk(3)
        u, v, _ = state.chunk(3)
        rank = (F.softplus(0.8 - (a - b) * (u - v)) * (u - v).abs()).mean()
        aux = rank + 0.75 * (a.sigmoid() - e.sigmoid()).abs().mean()
    if m.training:
        left, right, _ = clean.chunk(3)
        a, b, _ = y[:, 0].chunk(3)
        mask = (a != b).float()[:, None]
        first = torch.where(a[:, None, None] > 0, left, right)
        second = torch.where(a[:, None, None] > 0, right, left)
        expected = torch.cat([first, second], 2)
        # El segundo y tercer miembro tienen etiquetas del mismo grupo.
        par = F.smooth_l1_loss(
            future[:, :-2], expected.repeat(3, 1, 1)[:, 2:], beta=0.04, reduction="none"
        ).mean(2)
        aux = aux + 5 * (par * mask.repeat(3, 1)).mean()
        separated = (first - second).abs().mean(2) > 0.018
        ytrue = y[:, :1].expand_as(odds)
        compare = F.binary_cross_entropy_with_logits(odds, ytrue, reduction="none")
        aux = aux + 0.55 * (compare * (separated * mask).repeat(3, 1)).mean()
    # Supervisar la evolución de los contrastes entre zonas sin imponer una onda.
    resid = (c - clean).unflatten(2, (13, 3))
    centered = resid - resid.mean(2, keepdim=True)
    aux = aux + 2.0 * centered.abs().mean() + 1.8 * centered.diff(dim=1).abs().mean()
    observed = baseline.detach()
    residual = F.smooth_l1_loss(noise, observed - clean, beta=0.1)
    consistency = F.smooth_l1_loss(noise + c, observed, beta=0.1)
    # Modelar el error condicionado a la observación sin reducir artificialmente
    # la escala para empujar el color. La escala se audita fuera de muestra.
    dist = (zonal - clean).abs()
    color_loss = (
        w * (dist.mean(2) + 0.2 * (dist.detach() / width + width.log()).mean(2))
    ).mean()
    dynamic = F.smooth_l1_loss(zonal.diff(dim=1), clean.diff(dim=1), beta=0.04)
    # La pérdida del detector usa la misma mezcla de casos para las cuatro ramas.
    binary = F.binary_cross_entropy_with_logits(exists, state[:, -1])
    if m.training:
        ea, eb, ec = exists.chunk(3)
        ca, cb, _ = state[:, -1].chunk(3)
        contrast = (F.softplus(1.2 - (ea - eb) * (ca - cb)) * (ca - cb).abs()).mean()
        binary = (
            binary + 0.6 * contrast + 0.4 * (ea.sigmoid() - ec.sigmoid()).abs().mean()
        )
    # No se usa la fecha estimada para determinar si se acepta una toma.
    # Los pesos de fecha dependen sólo de la etiqueta de entrenamiento.
    emphasis = torch.exp(-0.5 * ((y[:, 1] - 7.0) / 1.05).square())
    focus = 1 + 3 * (m.family // 2) * emphasis
    valid = state[:, -1]

    def weighted(cost):
        return (focus * valid * cost).sum() / (focus * valid).sum().clamp(min=1)

    conditional = distribution[:, :38].log_softmax(1)
    ce = -(soft * conditional).sum(1) - 0.3 * (soft * retrospective.log_softmax(1)).sum(
        1
    )
    date_error = (conditional.exp() * axis).sum(1) - y[:, 1]
    calib = F.smooth_l1_loss(
        date_error, torch.zeros_like(date_error), beta=0.35, reduction="none"
    )
    bias = (
        (emphasis * valid * date_error).sum() / (emphasis * valid).sum().clamp(min=1)
    ).square()
    # Caída del déficit en un segundo y desvío respecto de 10 %.
    velocity = target[:, :-4] - target[:, 4:]
    kin = F.smooth_l1_loss(kinetics[:, 4:, 0], velocity, beta=0.02) + F.smooth_l1_loss(
        kinetics[:, :, 1], target - 0.10, beta=0.02
    )
    common = (zonal - clean).unflatten(2, (13, 3)).mean(2)
    shared = (common.abs().mean(2) * near).mean()
    # Último objetivo observado en cada prefijo. Nada de completar fuera del video.
    steps = torch.arange(38, device=x.device)[:, None] + x.new_tensor(
        [0, 2, 4, 8], dtype=torch.long
    )
    actual = target[:, steps.clamp(max=37)]
    valid_future = (steps < 38)[None, :, :]
    focus_tail = valid_future * (1.0 + 2.0 * torch.exp(-12.0 * (actual - 0.07).abs()))
    diff = actual[..., None] - quantiles
    tau = x.new_tensor([0.1, 0.5, 0.9])
    qloss = torch.maximum(tau * diff, (tau - 1.0) * diff).mean(-1)
    levels = (actual[..., None] <= x.new_tensor([0.10, 0.05, 0.01, 0.0])).float()
    o_loss = F.binary_cross_entropy_with_logits(
        thresholds, levels, reduction="none"
    ).mean(-1)
    projection = ((10 * qloss + o_loss) * focus_tail).sum() / focus_tail.sum()
    # Alinear la distribución del reloj entre la versión de referencia y
    # la perturbada. Nunca se trata la detención como un cruce.
    alignment = 0.0
    if m.training:
        est = (retrospective.softmax(1) * axis).sum(1)
        center, _, moved = est.chunk(3)
        mask = valid.chunk(3)[0]
        alignment = (
            mask * F.smooth_l1_loss(moved, center.detach(), beta=0.22, reduction="none")
        ).sum() / mask.sum().clamp(min=1)
    local_error = (retrospective.softmax(1) * axis).sum(1) - y[:, 1]
    local_cal = weighted(
        F.smooth_l1_loss(
            local_error, torch.zeros_like(local_error), beta=0.22, reduction="none"
        )
    )
    return (
        1.9 * projection
        + 0.9 * alignment
        + 1.6 * local_cal
        + 3.0 * color_loss
        + 1.5 * dynamic
        + 1.15 * weighted(ce)
        + 1.4 * binary
        + 1.1 * weighted(calib)
        + 0.24 * (m.family // 2) * bias
        + 2.2 * kin
        + 1.8 * shared
        + learn.mean() * 1.8
        + residual
        + consistency
        + 2 * term.mean()
        + term[:, -1].mean()
        + 3 * weighted(time)
        + scale
        + 0.55 * clock
        + 4 * ((target - d).abs() * w).mean()
        + 3 * F.smooth_l1_loss(c, clean, beta=0.09)
        + aux
    )
