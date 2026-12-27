"""Capilar 282. Contraste por ventana y anclaje del nivel absoluto de déficit."""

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
    tail = y[:, 39:44]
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


class Prefix(nn.Module):
    """Marcadores calculados solo con el prefijo de perfiles disponible."""

    def __init__(self):
        super().__init__()
        self.encoder = nn.Sequential(nn.Linear(92, 56), nn.SiLU())
        self.trace = nn.GRU(56, 40, batch_first=True)
        self.score = nn.Sequential(nn.Linear(40, 28), nn.SiLU(), nn.Linear(28, 3))

    def forward(self, x):
        ref = x[:, :, :14].unflatten(-1, (2, 7))
        zones = x[:, :, 14:66].unflatten(-1, (13, 4))
        light = ref[..., :3].mean(2, keepdim=True)
        refs = torch.cat([ref[..., :3] - light, ref[..., 3:]], -1)
        tissue = torch.cat([zones[..., :3] - light, zones[..., 3:]], -1)
        observations = torch.cat(
            [refs.flatten(2), tissue.flatten(2), x[:, :, 66:] * 12], -1
        )
        features = self.encoder(observations.clamp(-8, 8))
        return self.score(self.trace(features)[0])


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 2
        self.faint = True
        self.temporal = False
        self.consistency = True
        self.contrast = True
        self.evidence = False
        self.midpoint = self.family in (1, 3)
        self.absolute = self.family in (2, 3)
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

        self.shared = nn.Sequential(
            nn.Linear(144 * 4 + 5 + 9, 64), nn.SiLU(), nn.Linear(64, 3)
        )

        self.prefix = Prefix()

    def forward(
        self,
        x,
        aux=False,
        optical=False,
        diagnostics=False,
        conditional=False,
        uncertainty=False,
        report_markers=False,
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
        if report_markers:
            marker_logits = self.prefix(x)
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

        # Marginal normal por ventana. El factor u conserva la covariación
        # de una perturbación compartida a lo largo de la trayectoria.
        center = 0.1 + 0.20 * z[:, :, 0]
        diagonal = 0.006 + 0.10 * F.softplus(z[:, :, 1])
        factor = 0.25 * torch.tanh(z[:, :, 2]) if self.temporal else z[:, :, 2] * 0
        sigma = (diagonal.square() + factor.square()).sqrt()
        bands = torch.stack(
            [center - 1.281551566 * sigma, center, center + 1.281551566 * sigma], -1
        )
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
        if uncertainty:
            probability = 0.5 * (
                1 + torch.erf((0.1 - center) / (1.41421356237 * sigma))
            )
            curve = torch.stack([center, sigma, probability], -1)
            # El riesgo se aprende de contrastes de entrenamiento. El lector solo recibe una vista.
            observed = torch.cat(
                [curve[:, :12].mean(1), curve[:, 12:30].mean(1), curve[:, 30:].mean(1)],
                1,
            )
            shared = self.shared(torch.cat([f, stats, observed], 1).detach()).sigmoid()
            result = (*all_outputs, ready, sensitive, curve, shared, factor)
            if report_markers:
                return *result, marker_logits
            return result
        return *all_outputs, ready, sensitive


def proper(m, logits, y):
    truth = (y[:, 0:1] > 0) & (m.axis >= y[:, 1:2])
    index = 38 - truth.sum(1)
    score = (logits.softmax(1)[:, :38].cumsum(1) - truth.float()).square()
    return F.cross_entropy(logits, index) + 5 * score.mean() + 2 * score[:, -1].mean()


def loss(m, x, y):
    logits, _, _, _, _, bands = m(x, aux=True, optical=True)
    sigma = (bands[:, :, 2] - bands[:, :, 0]) / (2 * 1.281551566)
    error = y[:, 6:44] - bands[:, :, 1]
    known = y[:, 5:6]
    # La selección usa la misma puntuación marginal para las cuatro familias.
    marginal = gaussian_score(error, sigma, torch.zeros_like(sigma))
    return proper(m, logits, y) + 0.14 * (marginal * known[:, 0]).mean()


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


def shared_targets(mean, cross, center, y):
    """Para las dos mitades A y B, comparar vistas de un mismo proceso."""

    def same(err, limit):
        a, b = err.chunk(2)
        return ((a > limit) & (b > limit)) | ((a < -limit) & (b < -limit))

    wrong = (cross > 0.5) != (y[:, 0] > 0)
    a, b = wrong.chunk(2)
    tail = (center[:, -5:] - y[:, 39:44]).mean(1)
    targets = torch.stack([same(mean - y[:, 1], 0.5), a & b, same(tail, 0.02)], 1)
    valid = torch.stack([y[:, 0], torch.ones_like(mean), y[:, 5]], 1)
    return targets.float().repeat(2, 1) * valid, valid


def teach(m, x, views, labels):
    # Desactivar las máscaras aleatorias para que el desenlace medido sea el del lector.
    mode = m.training
    try:
        m.eval()
        batch = torch.cat([x, perturb_green(x, +0.12), perturb_green(x, -0.12), views])
        logits, _, mean, _, _, _, _, sensitive, curve, shared, _ = m(
            batch, aux=True, optical=True, diagnostics=True, uncertainty=True
        )
        n = len(x)
        target = sensitivity_target(logits[: 3 * n].detach())
        robust = F.binary_cross_entropy(sensitive[:n], target.clamp(0, 1))
        p = 1 - logits[3 * n :].detach().softmax(1)[:, 38]
        common, mask = shared_targets(
            mean[3 * n :].detach(), p, curve[3 * n :, :, 0].detach(), labels
        )
        scored = F.binary_cross_entropy(shared[3 * n :], common, reduction="none")
        return (
            0.25 * robust
            + 0.50 * ((mask * scored).sum(0) / mask.sum(0).clamp_min(1)).mean()
        )
    finally:
        m.train(mode)


def gaussian_score(error, sigma, factor):
    """Log-verosimilitud negativa por tiempo para Σ=diag(d²)+uuᵀ, salvo constante.

    Evaluar el término cuadrático por residuo condicionado evita cancelar
    magnitudes grandes cuando una sola componente explica casi todo el error.
    """
    precision = (sigma.square() - factor.square()).clamp_min(0.006**2).reciprocal()
    strength = (factor.square() * precision).sum(1)
    eta = (factor * precision * error).sum(1) / (1 + strength)
    residual = error - eta[:, None] * factor
    quadratic = (precision * residual.square()).sum(1) + eta.square()
    logdet = torch.log1p(strength) - precision.log().sum(1)
    return 0.5 * (quadratic + logdet) / error.shape[1]


def optical_score(truth, curve, factor, known):
    center, sigma, probability = curve.unbind(-1)
    error = truth - center
    marginal = gaussian_score(error, sigma, factor * 0)
    joint = gaussian_score(error, sigma, factor)
    # La puntuación marginal protege la calibración aun con dependencia temporal.
    likelihood = 0.50 * (marginal + joint)
    brier = (probability - (truth <= 0.10).float()).square().mean(1)
    robust = F.smooth_l1_loss(center, truth, beta=0.04, reduction="none").mean(1)
    return (
        (0.14 * likelihood + 0.7 * brier + 1.4 * robust) * known
    ).sum() / known.sum().clamp_min(1)


def marker_targets(axis, y):
    """Pasa el 90 %, lo pasó durante el último segundo y déficit >10–22 % casi plano."""
    truth = y[:, 6:44]
    age = axis - y[:, 1:2]
    reached = (y[:, 0:1] > 0) & (age >= 0)
    recent = reached & (age < 1.0)
    nearly = (truth > 0.10) & (truth <= 0.22)
    rolling = truth.unfold(1, 5, 1)
    spread = rolling.amax(-1) - rolling.amin(-1)
    flat = F.pad(spread <= 0.012, (4, 0), value=False)
    above = F.pad(rolling.amin(-1) > 0.10, (4, 0), value=False)
    stable = nearly & flat & above & (~reached) & (y[:, 5:6] > 0)
    return torch.stack([reached, recent, stable], -1).float()


def pair_order(blocks, device):
    # b grupos de cuatro vistas añadidas a 16b perfiles.
    a = torch.arange(4 * blocks, device=device)
    b = torch.arange(blocks, device=device) + 16 * blocks
    pos = torch.cat([a, b, b + 2 * blocks])
    neg = torch.cat([a + 4 * blocks, b + blocks, b + 3 * blocks])
    return pos, neg


def contrast_score(predicted, x, y, blocks):
    """Preservar magnitud y dirección de la brecha real en una pareja.

    El contraste empieza cuando la referencia difiere y hay información
    observable distinta. En el prefijo idéntico la única meta es igualdad.
    """
    pos, neg = pair_order(blocks, x.device)
    truth = y[:, 6:44]
    valid = (y[pos, 5:6] > 0) & (y[neg, 5:6] > 0)
    target = truth[neg] - truth[pos]
    different = (x[neg] != x[pos]).any(-1).float().cumsum(1) > 0
    active = (target.abs() > 1e-5) & different & valid
    before = (target.abs() <= 1e-5) & valid
    gap = predicted[neg] - predicted[pos]
    # Cuando aún no hay diferencia fisiológica premiar solo el acuerdo.
    residual = gap - torch.where(active, target, torch.zeros_like(target))
    band = (truth[neg] > 0.10) & (truth[neg] <= 0.12)
    w = active.float() * (1 + 0.60 * band.float()) + 0.22 * before.float()
    cost = F.smooth_l1_loss(
        residual / 0.06, torch.zeros_like(residual), beta=0.5, reduction="none"
    )
    per = (cost * w).sum(1) / w.sum(1).clamp_min(1)
    # Cambios de la brecha a medio segundo. No desplazar el gradiente a una ventana previa.
    eligible = active[:, 2:] & active[:, :-2]
    slope = (residual[:, 2:] - residual[:, :-2]) / 0.04
    changes = F.smooth_l1_loss(
        slope, torch.zeros_like(slope), beta=0.5, reduction="none"
    )
    return 0.34 * per.mean() + 0.08 * (
        changes * eligible
    ).sum() / eligible.sum().clamp_min(1)


def level_score(predicted, truth):
    """Divergencia de Bregman para media condicional, con curvatura mayor entre 80 y 98 %.

    La derivada respecto a la predicción es (predicción − verdad) por una
    función positiva de la predicción. Elegir ventanas según la etiqueta
    cambiaría el óptimo condicional, en especial alrededor del T90.
    """
    # Forma estable de la divergencia adicional. Evita restar potenciales
    # casi iguales y conserva exactamente cero si la predicción es correcta.
    target = truth.clamp(0.02, 0.20)
    inside = target - predicted.clamp(0.02, 0.20)
    extra = inside.square() + 2 * inside * (truth - target)
    delta = truth - predicted
    # φ″ = 1 fuera de la zona de interés y 4 en su interior.
    return (delta.square() + 3 * extra) / (2 * 0.06**2)


def anchor_score(predicted, y, blocks, midpoint):
    valid = y[:, 5] > 0
    truth = y[:, 6:44]
    if midpoint:
        pos, neg = pair_order(blocks, y.device)
        predicted = (predicted[pos] + predicted[neg]) / 2
        truth = (truth[pos] + truth[neg]) / 2
        valid = valid[pos] & valid[neg]
    score = level_score(predicted, truth).mean(1)
    return (score * valid).sum() / valid.sum().clamp_min(1)


def objective(m, x, y, blocks):
    logits, trust, mean, _, near, bands, ready, _, curve, _, factor, markers = m(
        x,
        aux=True,
        optical=True,
        diagnostics=True,
        conditional=True,
        uncertainty=True,
        report_markers=True,
    )
    value = proper(m, logits, y)
    value = value + 0.75 * F.binary_cross_entropy_with_logits(
        markers, marker_targets(m.axis, y)
    )
    if m.contrast:
        value = value + contrast_score(curve[:, :, 0], x, y, blocks)
    if m.midpoint:
        value = value + 0.30 * anchor_score(curve[:, :, 0], y, blocks, True)
    if m.absolute:
        value = value + 0.22 * anchor_score(curve[:, :, 0], y, blocks, False)
    # Últimos 4b perfiles en orden cruce A, control A, cruce B, control B.
    odds = logits[-4 * blocks :, :38].logsumexp(1)
    pa, na, pb, nb = odds.chunk(4)
    rank = F.softplus(0.75 - torch.cat([pa - na, pb - nb])).mean()
    value = value + 0.24 * rank
    if m.consistency:
        # Mismo déficit, estado y reloj ante combinaciones distintas de movimiento y luz.
        a, b = curve[-4 * blocks :, :, 0].chunk(2)
        qa, qb = odds.sigmoid().chunk(2)
        ta, _, tb, _ = mean[-4 * blocks :].chunk(4)
        value = (
            value
            + 1.0 * F.smooth_l1_loss(a, b, beta=0.04)
            + 0.80 * (qa - qb).square().mean()
            + 0.12 * F.smooth_l1_loss(ta, tb, beta=0.4)
        )
    stable, known = plateau(y)
    known = known & (y[:, 0] > 0)
    error = F.binary_cross_entropy(ready, stable.float(), reduction="none")
    value = value + 0.35 * (error * known).sum() / known.sum().clamp(min=1)
    err = mean - y[:, 1]
    valid = y[:, 0] > 0
    outcomes = torch.stack([valid & (err.abs() < 0.5), valid & (err.abs() < 1)], 1)
    value = value + 0.65 * F.binary_cross_entropy_with_logits(trust, outcomes.float())
    value = value + optical_score(y[:, 6:44], curve, factor, y[:, 5])
    absent = y[:, 0] == 0
    halt = F.binary_cross_entropy_with_logits(near, y[:, 4], reduction="none")
    return value + 0.35 * (halt * absent).sum() / absent.sum().clamp_min(1)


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

    twin_generator = torch.Generator(device=device).manual_seed(270151 + index % 2)
    pool = hist[y[hist, 44] >= 0]
    assert len(pool) > 0 and batch % 16 == 0
    assert torch.all(y[y[pool, 44].long(), 0] == 1)
    assert torch.all(y[y[pool, 2].long(), 44] == y[y[pool, 44].long(), 2])
    main = [
        p
        for k, p in model.named_parameters()
        if not k.startswith(("shared.", "sensitivity.", "prefix."))
    ]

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

        b = batch // 16
        first = pool[
            torch.randint(len(pool), (b,), device=device, generator=twin_generator)
        ]
        second = y[first, 44].long()
        contrast = torch.cat([first, y[first, 2].long(), second, y[second, 2].long()])
        views = x[contrast]
        label = y[contrast]
        score = objective(
            model, torch.cat([frame, views]), torch.cat([y[ids], label]), b
        )
        score = score + teach(model, x[ids[-(batch // 8) :]], views, label)
        score.backward()
        torch.nn.utils.clip_grad_norm_(main, 1.0)
        torch.nn.utils.clip_grad_norm_(model.sensitivity.parameters(), 1.0)
        torch.nn.utils.clip_grad_norm_(model.shared.parameters(), 1.0)
        torch.nn.utils.clip_grad_norm_(model.prefix.parameters(), 1.0)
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
        "contrast": model.contrast,
        "absolute": model.absolute,
        "midpoint": model.midpoint,
        "evidence": model.evidence,
        "temporal": model.temporal,
        "consistency": model.consistency,
        "twinSeed": 270151 + index % 2,
        "positiveTwins": len(pool),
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
