"""Capilar 258. Invariancia a desplazamientos del atlas frente a cambios de T90."""

import time

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn


def color(rgb):
    return torch.stack((rgb[..., 1] - rgb[..., 0], rgb[..., 1] - rgb[..., 2]), -1)


def geometry():
    """Coordenadas del atlas 80, centro y coronas de cuatro y ocho zonas."""
    a = torch.arange(8) * (torch.pi / 4)
    ring = torch.stack([torch.cos(a), torch.sin(a)], 1)
    points = torch.cat([torch.zeros(1, 2), 0.78 * ring[::2], 1.49 * ring])
    distance = (points[:, None] - points[None]).square().sum(-1)
    links = torch.exp(-distance / (2 * 0.82**2)) * (1 - torch.eye(13))
    return points, links / links.sum(-1, keepdim=True)


def neighbors(value, links):
    return torch.matmul(links, value)


def repair(p, grad, links):
    """Contrastar cada zona con sus vecinas y atenuar discordancias de baja calidad."""
    signal = p[..., :3]
    quality = p[..., 3:4].clamp(0, 1)
    w = 0.10 + quality
    norm = neighbors(w, links)
    avg = neighbors(signal * w, links) / norm
    delta = signal - avg
    energy = (delta / 0.34).square().mean(-1, keepdim=True)
    irregular = energy / (1 + energy)
    # Con buena trazabilidad, solo moderar cambios muy localizados.
    # Con baja trazabilidad, preferir el vecindario cuando conserva su calidad.
    amount = ((1 - quality) * 0.65 + irregular * 0.30) * (norm / 0.70).clamp_max(1)
    # Un máximo local brillante, discordante con los vecinos, atenúa su propia contribución.
    bright = (delta.mean(-1, keepdim=True) - 0.24).relu()
    optical = bright.square() / (bright.square() + 0.25)
    amount = amount + (0.95 - amount) * optical * 0.8
    rgb = signal - amount * delta
    return torch.cat([rgb, p[..., 3:4]], -1), grad * (1 - amount), amount


def local(x, faint, links):
    """Representación absoluta y contraste centrado con ganancia acotada por toma."""
    p = x[:, :, 14:66].unflatten(-1, (13, 4))
    g = x[:, :, 66:].unflatten(-1, (13, 2))
    p, grad, _ = repair(p, g, links)
    rgb = p[..., :3]
    r = x[:, :, :14].unflatten(-1, (2, 7))
    mean = r[..., :3].mean(2, keepdim=True)
    centered = rgb - mean
    ref = x[:, :, :14]
    chroma = color(centered)
    delta = torch.diff(chroma, dim=1, prepend=chroma[:, :1])
    normalized = None
    if faint:
        # Conservamos las diferencias físicas y aportamos una segunda escala.
        # La ganancia deriva del RMS temporal con un suelo de ruido de 0,10.
        quality = 0.1 + p[..., 3:4].clamp(0, 1)
        weight = quality / quality.sum(1, keepdim=True)
        average = (chroma * weight).sum(1, keepdim=True)
        deviation = chroma - average
        power = (weight * deviation.square()).sum(1, keepdim=True)
        scale = torch.rsqrt(power + 0.01)
        normalized = torch.cat([deviation * scale, delta * scale], -1).clamp(-6, 6)
        rim = rgb - rgb[:, :, 5:].mean(2, keepdim=True)
        p = torch.cat([rim, p[..., 3:]], -1)
        ref = torch.cat([r[..., :3] - mean, r[..., 3:]], -1).flatten(2)
    base = torch.cat([p, centered, chroma, delta, grad * 12], -1)
    return ref, base.clamp(-8, 8), chroma[..., 0], normalized


def perturb_green(x, scale):
    """Sonda controlada en 4 log, verde del tejido y sin alterar referencias."""
    axis = torch.arange(x.shape[1], device=x.device, dtype=x.dtype) * 0.25 + 0.5
    ramp = 0.5 + 0.5 * torch.tanh((axis - 4.0) / 0.85)
    result = x.clone()
    result[:, :, 15:66:4] += float(scale) * ramp[None, :, None]
    return result


def plateau(y):
    """Recuperación al 90 %, déficit final absoluto ≤5 % y rango de cola ≤2 %."""
    tail = y[:, -5:]
    stable = (tail.amax(1) - tail.amin(1) <= 0.02) & (tail[:, -1].abs() <= 0.05)
    return stable & (y[:, 0] > 0), y[:, 5] > 0


def nuisance(x, points, links, faint, params):
    """Perturbaciones de perfiles alrededor de un centro móvil. No cambian la etiqueta."""
    p = x[:, :, 14:66].unflatten(-1, (13, 4))
    r = x[:, :, :14].unflatten(-1, (2, 7))
    g = x[:, :, 66:].unflatten(-1, (13, 2))
    u = params[:, None, None, :]
    phase = x.new_ones((1, x.shape[1], 1, 1)).cumsum(1) / x.shape[1]
    if faint:
        # Bajar solo la parte cromática relativa en lugar de oscurecer toda la toma.
        # La pendiente espacial y el ruido temporal podrán dominar la rama tenue.
        relative = p[..., :3] - r[..., :3].mean(2, keepdim=True)
        chromatic = relative - relative.mean(-1, keepdim=True)
        active = u[..., 0:1] < 0.60
        gain = torch.where(active, 0.28 + 0.62 * u[..., 1:2], 1.0)
        slope = points @ (u[..., 2:4] - 0.5).transpose(-1, -2)
        gain = (gain + active * 0.12 * slope).clamp(0.20, 1.0)
        p = torch.cat([p[..., :3] + (gain - 1) * chromatic, p[..., 3:]], -1)
        # Unas tomas atenúan también el gradiente. Otras mantienen su escala.
        g = torch.where(u[..., 4:5] < 0.5, g * gain, g)
    # Deriva o pulso de intensidad verde común a las zonas, inclinado espacialmente.
    wave = 0.5 + 0.5 * torch.tanh(
        (phase - u[..., 37:38]) / (0.02 + 0.18 * u[..., 38:39])
    )
    spot = 4 * wave * (1 - wave)
    shape = torch.where(u[..., 39:40] < 0.30, spot, wave)
    level = (u[..., 40:41] < 0.58) * (u[..., 41:42] - 0.5) * 0.36
    slope = points @ (u[..., 42:44] - 0.5).transpose(-1, -2)
    p = torch.cat(
        [p[..., :1], p[..., 1:2] + (1 + 0.4 * slope) * shape * level, p[..., 2:]],
        -1,
    )
    # Todos los brazos incluyen la corrección anatómica y sus perturbaciones.
    # Desplazamiento angular y deformación pequeños, distintos según el radio.
    angle = (
        (u[..., 25:26] < 0.38)
        * torch.sin(6.28318 * (phase + u[..., 26:27]))
        * (0.25 + 0.45 * u[..., 27:28])
    )

    def spin(data):
        pieces = [data[:, :, :1]]
        for ring, scale in [(data[:, :, 1:5], 0.40), (data[:, :, 5:], 1.0)]:
            previous = torch.where(angle > 0, ring.roll(1, 2), ring.roll(-1, 2))
            pieces.append(ring + angle.abs() * scale * (previous - ring))
        return torch.cat(pieces, 2)

    p = spin(p)
    g = spin(g)
    # Marca luminosa móvil sumada en intensidad lineal respecto al reposo virtual.
    center = torch.cat(
        [
            (phase - 0.5) * (u[..., 28:29] - 0.5) * 9,
            (u[..., 29:30] - 0.5) * 2.4 + 0 * phase,
        ],
        -1,
    )
    radius = 0.30 + 0.45 * u[..., 30:31]
    lobe = torch.exp(-0.5 * ((points - center) / radius).square().sum(-1, keepdim=True))
    strength = (u[..., 31:32] < 0.34) * (0.15 + 0.80 * u[..., 32:33])
    tone = 0.65 + 0.70 * u[..., 33:36]
    # Mismo supuesto de normalización 4 log que el atlas. No modela el recorte de señal.
    raw = p[..., :3]
    mixed = raw + 4 * torch.log1p(lobe * strength * tone * torch.exp(-raw * 0.25))
    p = torch.cat([mixed, p[..., 3:]], -1)
    # Desplazamiento de una región a través del atlas durante la toma.
    center = (u[..., 10:12] - 0.5) * 2.5 + (phase - 0.5) * (u[..., 12:14] - 0.5) * 3
    radius = 0.35 + 0.55 * u[..., 14:15]
    position = torch.exp(
        -0.5 * ((points - center) / radius).square().sum(-1, keepdim=True)
    )
    moment = torch.exp(
        -0.5 * ((phase - u[..., 15:16]) / (0.04 + 0.27 * u[..., 16:17])).square()
    )
    amount = (u[..., 17:18] < 0.35) * position * moment
    # Pérdida de identidad local. Contaminación por el tejido vecino o por el entorno.
    donor = torch.where(
        u[..., 18:19] < 0.5,
        neighbors(p[..., :3], links),
        r[..., :3].mean(2, keepdim=True),
    )
    altered = p[..., :3] + amount * (donor - p[..., :3])
    p = torch.cat([altered, p[..., 3:] * (1 - amount)], -1)
    g = g * (1 - amount)
    return torch.cat([r.flatten(2), p.flatten(2), g.flatten(2)], -1)


def paired(x, model, generator):
    """Los gemelos comparten exactamente la misma perturbación."""
    n = len(x)
    assert n % 4 == 0
    # Lote de 1/4 cruces emparejados, 1/4 controles emparejados, 1/2 libres.
    z = torch.rand(3 * n // 4, 44, generator=generator, device=x.device)
    params = torch.cat([z[: n // 4], z], 0)
    return nuisance(x, model.points, model.links, model.faint, params)


def change(z, amount):
    past = torch.cat([z[:, :1].expand(-1, amount, -1), z[:, :-amount]], 1)
    future = torch.cat([z[:, amount:], z[:, -1:].expand(-1, amount, -1)], 1)
    return torch.cat([z - past, future - z], -1)


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 2
        self.faint = True
        self.invariant = self.family in (1, 3)
        self.regional = self.family in (2, 3)
        points, links = geometry()
        self.register_buffer("points", points, persistent=False)
        self.register_buffer("links", links, persistent=False)
        self.residual = nn.Sequential(nn.Linear(144, 48), nn.SiLU(), nn.Linear(48, 3))
        self.near = nn.Sequential(nn.Linear(144 * 4, 48), nn.SiLU(), nn.Linear(48, 1))
        self.register_buffer("axis", torch.arange(38) * 0.25 + 0.5)
        self.node = nn.Sequential(
            nn.Linear(13, 36),
            nn.SiLU(),
            nn.Linear(36, 24),
            nn.SiLU(),
        )
        self.embed = nn.Sequential(
            nn.Linear(4 * 24 + 15 + 12, 96), nn.SiLU(), nn.Dropout(0.08)
        )
        self.past = nn.GRU(
            96, 72, 2, batch_first=True, bidirectional=True, dropout=0.12
        )
        self.norm = nn.LayerNorm(144)
        self.date = nn.Sequential(nn.Linear(144, 64), nn.SiLU(), nn.Linear(64, 1))
        self.trajectory = nn.Sequential(
            nn.Linear(144 * 4, 64), nn.SiLU(), nn.Linear(64, 2)
        )
        self.trust = nn.Sequential(
            nn.Linear(144 * 4 + 5, 64), nn.SiLU(), nn.Linear(64, 2)
        )

        self.plateau = nn.Sequential(
            nn.Linear(144 * 4, 48), nn.SiLU(), nn.Linear(48, 1)
        )
        self.sensitivity = nn.Sequential(
            nn.Linear(144 * 4 + 5, 48), nn.SiLU(), nn.Linear(48, 1)
        )
        self.parallel = (
            nn.Sequential(nn.Linear(4, 24), nn.SiLU(), nn.Linear(24, 24))
            if self.faint
            else None
        )

        if self.regional:
            # Variables de estabilidad relativas a la propia corona, centro vs borde.
            self.reliability = nn.Sequential(
                nn.Linear(8, 16), nn.SiLU(), nn.Linear(16, 1)
            )
            self.extra = nn.Sequential(
                nn.Linear(3 * 24, 96), nn.SiLU(), nn.Linear(96, 96)
            )

    def regional_context(self, z, rg, x):
        quality = x[:, :, 17:66:4].clamp(0, 1)
        gradient = x[:, :, 66:].unflatten(-1, (13, 2)).abs().sum(-1) * 12
        delta = torch.diff(rg, dim=1, prepend=rg[:, :1])

        def pool(slice_):
            def center(v):
                v = v[:, :, slice_]
                return v - v.mean(2, keepdim=True)

            local = quality[:, :, slice_]
            dev = center(rg)
            diff = center(delta)
            stats = torch.stack(
                [
                    local,
                    gradient[:, :, slice_],
                    dev,
                    dev.abs(),
                    diff,
                    diff.abs(),
                    center(gradient),
                    center(quality),
                ],
                -1,
            )
            weights = self.reliability(stats).softmax(2)
            return (z[:, :, slice_] * weights).sum(2)

        core = pool(slice(0, 5))
        rim = pool(slice(5, 13))
        return self.extra(torch.cat([core, rim, core - rim], -1))

    def forward(
        self, x, aux=False, optical=False, diagnostics=False, conditional=False
    ):
        ref, localdata, rg, parallel = local(x, self.faint, self.links)
        # Evidencia del antes y después para fechar retrospectivamente.
        level = torch.stack(
            [rg.mean(2), rg[:, :, :5].mean(2), rg[:, :, 5:].mean(2)], -1
        )
        z = self.node(localdata)
        if parallel is not None:
            z = z + self.parallel(parallel)
        summary = z.mean(2)
        ctx = torch.cat(
            [
                z[:, :, 0],
                z[:, :, 1:5].mean(2),
                z[:, :, 5:].mean(2),
                summary,
                change(level, 2),
                change(level, 6),
                ref,
                self.axis[None, :, None].expand(len(x), -1, -1) / 10,
            ],
            -1,
        )
        encoded = self.embed(ctx)
        if self.regional:
            encoded = encoded + self.regional_context(z, rg, x)
        h = self.norm(self.past(encoded)[0])
        f = torch.cat(
            [h[:, :10].mean(1), h[:, 10:23].mean(1), h[:, 23:].mean(1), h[:, -1]], 1
        )
        v = self.trajectory(f)
        # Misma matriz de 213. El único reloj tiene peso de mezcla uno.
        gate = v[:, :1]
        timing = self.date(h).squeeze(-1).log_softmax(1)
        logits = torch.cat([timing + gate, torch.zeros_like(gate)], 1)
        if not aux:
            return logits
        p = timing.exp()
        mean = (p * (self.axis - 0.125)).sum(1)
        var = (p * (self.axis - 0.125 - mean[:, None]).square()).sum(1)
        mass = p.unfold(1, 4, 1).sum(2).amax(1)
        stats = torch.stack(
            [mean / 10, var.sqrt(), mass, -(p * timing).sum(1), gate[:, 0]], 1
        )
        a, b = self.trust(torch.cat([f, stats], 1).detach()).unbind(-1)
        # P(error <0,5) <= P(error <1) <= P(cruce) por construcción.
        wide = gate[:, 0].detach().sigmoid() * a.sigmoid()
        conf = torch.stack([wide * b.sigmoid(), wide], 1).clamp(1e-6, 1 - 1e-6)
        basic = logits, torch.logit(conf), mean, var
        if not optical:
            return basic
        z = self.residual(h)
        # Cuantiles 0,1 / 0,5 / 0,9 directamente en unidades de déficit óptico.
        m = z[:, :, 0] * 0.20 + 0.10
        lo = m - 0.10 * F.softplus(z[:, :, 1])
        hi = m + 0.10 * F.softplus(z[:, :, 2])
        bands = torch.stack([lo, m, hi], -1)
        # Estados mutuamente excluyentes. La detención pertenece al no cruce.
        # Entrenamos la condición solo donde está definida y exponemos la conjunta.
        near = self.near(f).flatten()
        if not conditional:
            halt = (-gate[:, 0]).sigmoid() * near.sigmoid()
            near = torch.logit(halt.clamp(1e-8, 1 - 1e-7))
        all_outputs = (*basic, near, bands)
        if not diagnostics:
            return all_outputs
        ready = self.plateau(f).flatten().sigmoid()
        if not conditional:
            ready = gate[:, 0].sigmoid() * ready
        sensitive = (
            self.sensitivity(torch.cat([f, stats], 1).detach()).flatten().sigmoid()
        )
        return *all_outputs, ready, sensitive


def proper(m, logits, y):
    truth = (y[:, 0:1] > 0) & (m.axis >= y[:, 1:2])
    index = 38 - truth.sum(1)
    score = (logits.softmax(1)[:, :38].cumsum(1) - truth.float()).square()
    return F.cross_entropy(logits, index) + 5 * score.mean() + 2 * score[:, -1].mean()


def loss(m, x, y):
    return proper(m, m(x), y)


def quantize(signal, rest, levels):
    """Aproxima redondeo sRGB en el dominio de 4 log de intensidad con suelo de 0,012."""
    # El reposo exacto es desconocido. Las referencias virtuales cubren solo
    # niveles sRGB mayores que 0,04045, por lo que usan la rama potencial.
    offset = 0.012
    base = ((rest + 0.055) / 1.055).pow(2.4) + offset
    observed = base * torch.exp(signal * 0.25) - offset
    valid = (observed >= 0) & (observed <= 1)
    linear = observed.clamp(0, 1)
    srgb = torch.where(
        linear <= 0.0031308, linear * 12.92, 1.055 * linear.pow(1 / 2.4) - 0.055
    )

    def rounded(z):
        q = torch.round(z * levels) / levels
        return (
            torch.where(q <= 0.04045, q / 12.92, ((q + 0.055) / 1.055).pow(2.4))
            + offset
        )

    result = torch.log(rounded(srgb) / rounded(rest)) * 4
    # Mantener el reposo y no transformar intensidades que este reposo
    # hipotético no puede explicar sin saturación.
    return torch.where(valid & (signal != 0), result.clamp(-8, 8), signal)


def sensitivity_target(logits):
    """TV media frente al mismo vídeo con deriva positiva y negativa."""
    base, plus, minus = logits.softmax(1).chunk(3)
    return 0.25 * ((base - plus).abs().sum(1) + (base - minus).abs().sum(1))


def teach_sensitivity(m, x):
    # Sin dropout en la red docente, la señal refleja la intervención y no el azar.
    # La cabeza aprende a anticipar la inestabilidad sin modificar el propio reloj.
    mode = m.training
    try:
        m.eval()
        batch = torch.cat([x, perturb_green(x, +0.12), perturb_green(x, -0.12)])
        out = m(batch, aux=True, optical=True, diagnostics=True)
        target = sensitivity_target(out[0].detach())
        return F.binary_cross_entropy(out[-1][: len(x)], target.clamp(0, 1))
    finally:
        m.train(mode)


def transport(x, points, offset):
    """Muestreo desplazado sobre un atlas discreto, sin alterar el reloj ni las referencias.

    offset en unidades del atlas [vídeo, instante, zona o 1, xy]. La interpolación
    de gradientes es aproximada. No reconstruye los píxeles fuera de las 13 zonas.
    """
    channels = torch.cat(
        [x[:, :, 14:66].unflatten(-1, (13, 4)), x[:, :, 66:].unflatten(-1, (13, 2))], -1
    )
    sample = points + offset
    dist2 = (sample.unsqueeze(-2) - points).square().sum(-1)
    kernel = (-dist2 / (2 * 0.33**2)).softmax(-1)
    strength = (offset.square().sum(-1, keepdim=True).sqrt() / 0.34).clamp_max(1)
    shifted = channels + strength * (kernel @ channels - channels)
    return torch.cat(
        [x[:, :, :14], shifted[..., :4].flatten(2), shifted[..., 4:].flatten(2)], -1
    )


def motion(x, points, generator):
    """Deriva, torsión y cizallamiento emparejados en cruces y controles."""
    n = len(x) // 2
    u = torch.rand(n, 1, 1, 8, device=x.device, generator=generator)
    t = torch.linspace(0, 1, x.shape[1], device=x.device)[None, :, None, None]
    a = 6.283185 * (t * (0.45 + 1.65 * u[..., 0:1]) + u[..., 1:2])
    wave = torch.sin(a) - torch.sin(a[:, :1])
    shift = wave * (u[..., 2:4] - 0.5) * 0.95
    tangent = torch.stack([-points[:, 1], points[:, 0]], 1)
    twist = wave * (u[..., 4:5] - 0.5) * 0.42 * tangent
    stretch = torch.sin(t * 3.141593) * (u[..., 5:7] - 0.5) * 0.50 * points
    offset = (shift + twist + stretch) * (0.5 + 0.6 * u[..., 7:8])
    return transport(x, points, torch.cat([offset, offset]))


def compare(logits, mean, near, n):
    """12 cruces, 12 controles gemelos y dos vistas para cada uno con lote 96."""

    def views(z):
        return torch.cat([z[:n], z[2 * n : 3 * n]]), z[-2 * n :]

    cross = 1 - logits.softmax(-1)[:, 38]
    state = torch.stack([cross, (1 - cross) * near.sigmoid()], -1)
    a, b = views(state)
    # La repetibilidad de la fecha solo importa si el cruce sí ocurrió.
    p, q = views(logits[:, :38].softmax(1).cumsum(1))
    first, second = views(mean)
    consistency = 3 * (a - b).square().mean() + 5 * (p[:n] - q[:n]).square().mean()
    consistency = consistency + 0.45 * F.smooth_l1_loss(
        first[:n], second[:n], beta=0.30
    )
    return consistency


def objective(m, x, y, pairs):
    logits, trust, mean, _, near, bands, ready, _ = m(
        x, aux=True, optical=True, diagnostics=True, conditional=True
    )
    value = proper(m, logits, y)
    if m.invariant:
        value = value + compare(logits, mean, near, pairs)
    # Retener la discriminación cuando cambia el fenómeno con la misma perturbación.
    # Las dos vistas se entrenan con la verdad conocida incluso en el control.
    odds = logits[-2 * pairs :, :38].logsumexp(-1) - logits[-2 * pairs :, 38]
    value = value + 0.22 * F.softplus(0.7 - odds[:pairs] + odds[pairs:]).mean()
    stable, known = plateau(y)
    known = known & (y[:, 0] > 0)
    error = F.binary_cross_entropy(ready, stable.float(), reduction="none")
    value = value + 0.35 * (error * known).sum() / known.sum().clamp(min=1)
    # La cabeza de suficiencia anticipa dos riesgos para una toma aislada.
    # Por diseño no modifica el extractor ni recibe el tiempo real como entrada.
    err = mean - y[:, 1]
    valid = y[:, 0] > 0
    outcomes = torch.stack([valid & (err.abs() < 0.5), valid & (err.abs() < 1)], 1)
    value = value + 0.65 * F.binary_cross_entropy_with_logits(trust, outcomes.float())
    delta = y[:, 6:, None] - bands
    tau = delta.new_tensor([0.1, 0.5, 0.9])
    pinball = torch.maximum(tau * delta, (tau - 1) * delta)
    # Solo el subconjunto con curva conocida aporta gradiente de cuantiles.
    mask = y[:, 5:6, None]
    w = 1 + 2 * torch.exp(-((y[:, 6:, None] - 0.1) / 0.08).square())
    optical = (pinball * w * mask).sum() / (3 * (mask * w).sum().clamp(min=1))
    absent = y[:, 0] == 0
    halt = F.binary_cross_entropy_with_logits(near, y[:, 4], reduction="none")
    value = (
        value + 5 * optical + 0.35 * (halt * absent).sum() / absent.sum().clamp(min=1)
    )
    return value


def train(index, data, device, steps=3200, batch=96, limit=200.0):
    start = time.monotonic()
    torch.manual_seed(2160073 + index % 2)
    x, y = data["entrena"]
    model = Net(index).to(device)
    old = torch.nonzero(y[:, 3] == 0).flatten()
    hist = torch.nonzero((y[:, 3] == 0) & (y[:, 2] >= 0)).flatten()
    assert batch % 8 == 0 and len(old) == len(y) and len(hist) > 0
    assert torch.all(y[y[hist, 2].long(), 0] == 0)
    generator = torch.Generator(device=device).manual_seed(216302 + index % 2)

    augmentation = torch.Generator(device=device).manual_seed(258107 + index % 2)

    motion_generator = torch.Generator(device=device).manual_seed(258151 + index % 2)

    def sample(pool, n):
        return pool[torch.randint(len(pool), (n,), device=device, generator=generator)]

    opt = torch.optim.AdamW(
        model.parameters(), lr=0.001, weight_decay=0.01, fused=device == "cuda"
    )
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=0.0016, total_steps=steps, pct_start=0.11
    )
    history = []
    best = float("inf")
    running = []
    for i in range(1, steps + 1):
        opt.zero_grad(set_to_none=True)
        pos = sample(hist, batch // 4)
        ids = torch.cat([pos, y[pos, 2].long(), sample(old, batch // 2)])
        frame = paired(x[ids], model, augmentation)
        n = batch // 8
        region = torch.cat([frame[:n], frame[2 * n : 3 * n]])
        duplicate = motion(region, model.points, motion_generator)
        labels = torch.cat([ids, ids[:n], ids[2 * n : 3 * n]])
        score = objective(model, torch.cat([frame, duplicate]), y[labels], n)
        score = score + 0.25 * teach_sensitivity(model, x[ids[-(batch // 8) :]])
        score.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        running.append(score.detach())
        if (
            i == 1
            or i % 100 == 0
            or i == steps
            or (i % 20 == 0 and time.monotonic() - start > limit)
        ):
            model.eval()
            with torch.inference_mode():
                value = loss(model, *data["verifica"]).item()
            model.train()
            average = torch.stack(running).mean().item()
            running = []
            assert np.isfinite(value + average)
            if value < best:
                selected = i
                best = value
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
                }
            history.append(
                {
                    "step": i,
                    "seconds": time.monotonic() - start,
                    "loss": average,
                    "verification": value,
                }
            )
            if time.monotonic() - start > limit:
                break
    return state, {
        "index": index,
        "channels": x.shape[2],
        "family": index // 2,
        "faint": model.faint,
        "invariant": model.invariant,
        "regional": model.regional,
        "motionSeed": 258151 + index % 2,
        "additionalViews": batch // 4 * i,
        "initializationSeed": 2160073 + index % 2,
        "samplingSeed": 216302 + index % 2,
        "perturbationSeed": 258107 + index % 2,
        "parameters": sum(p.numel() for p in model.parameters()),
        "history": history,
        "steps": i,
        "selected": selected,
        "batch": batch,
        "examples": batch * i,
        "train": len(x),
        "validation": len(data["verifica"][0]),
    }
