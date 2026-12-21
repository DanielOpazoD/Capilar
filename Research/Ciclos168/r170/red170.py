"""Red de investigación 170. Reconstrucción retrospectiva dentro del intervalo observado."""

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

        # Familias 0 y 1 convencionales, 2 y 3 con sustracción común.
        # Las impares restauran color con supervisión independiente del T90.
        self.register_buffer("mask", torch.ones(1, 1, 13, 1))
        self.status = nn.Linear(64, 4)
        self.memory = nn.Linear(64, 39)
        self.predict = nn.Sequential(nn.Linear(64, 48), nn.SiLU(), nn.Linear(48, 3))
        self.gate = nn.Sequential(nn.Linear(64 + 9, 32), nn.SiLU(), nn.Linear(32, 3))
        self.register_buffer("horizons", torch.tensor([0.5, 1.0, 2.0]))

        # Toma el historial local, con pesos compartidos entre las 13 zonas.
        # La última capa parte del operador identidad.
        self.restore = nn.Sequential(
            nn.Linear(24, 40), nn.SiLU(), nn.Linear(40, 24), nn.SiLU(), nn.Linear(24, 3)
        )
        nn.init.zeros_(self.restore[-1].weight)
        nn.init.zeros_(self.restore[-1].bias)

        # Indicadores por zona de cuantización, ruido y desacuerdo de canal.
        self.quality = nn.Sequential(nn.Linear(12, 24), nn.SiLU(), nn.Linear(24, 1))
        self.confirm = nn.Sequential(nn.Linear(64, 32), nn.SiLU(), nn.Linear(32, 2))

        # El segundo recorrido permite corregir el pasado al cerrar la grabación.
        self.backward_context = nn.Sequential(
            *[Left(64, j) for j in (1, 2, 4, 8, 16)], nn.LayerNorm(64)
        )
        self.trace = nn.Sequential(nn.Linear(128, 64), nn.SiLU(), nn.Linear(64, 5))
        self.absent = nn.Linear(64, 1)

    def retrospective(self, f):
        b = self.backward_context(f.flip(1)).flip(1)
        deficits, evolution, vote, location, scale = self.trace(
            torch.cat([f, b], -1)
        ).unbind(-1)
        logits = torch.cat([location, self.absent(f[:, -1])], 1)
        return deficits, evolution, vote, logits, 0.004 + 0.18 * scale.sigmoid()

    def repair(self, packed):
        cells = packed[:, :, 14:].unflatten(2, (13, 4))
        v = cells[:, :, :, :3]
        q = cells[:, :, :, 3:]
        near = self.weights @ v
        prev = torch.cat([v[:, :1], v[:, :-1]], 1)
        avg = (v * q.clamp_min(0.1)).sum(2, keepdim=True) / q.clamp_min(0.1).sum(
            2, keepdim=True
        )
        ref = torch.cat([packed[:, :, :3], packed[:, :, 7:10]], 2)[:, :, None].expand(
            -1, -1, 13, -1
        )
        delta = v - prev
        features = torch.cat(
            [
                v,
                v - near,
                v - avg,
                delta,
                delta - self.weights @ delta,
                ref,
                q,
                packed[:, :, [6, 13]][:, :, None].expand(-1, -1, 13, -1),
            ],
            3,
        )
        # Promedio acumulado, nunca usa cuadros futuros.
        residuals = torch.cat(
            [
                delta.abs(),
                (v - near).abs(),
                (delta - self.weights @ delta).abs(),
                (delta - delta.mean(-1, keepdim=True)).abs(),
            ],
            3,
        )
        history = (
            residuals.mean(2).cumsum(1)
            / torch.arange(1, v.shape[1] + 1, device=v.device)[None, :, None]
        )
        quality = self.quality(torch.log1p(50 * history))
        correction = 0.18 * torch.tanh(self.restore(features))
        return v, correction, quality

    def recover(self, packed):
        v, correction, quality = self.repair(packed)
        mix = ((quality.sigmoid() - 0.45) / 0.45).clamp(0, 1)
        return v + mix[:, :, :, None] * correction

    def supervise(self, compressed, original, step):
        # Muestreo distinto del generador aleatorio de lotes de perfusión.
        rows = (torch.arange(32, device=compressed.device) * 37 + step * 31) % len(
            original
        )
        target = original[rows]
        source = torch.cat([compressed[rows], target[:8]], 0)
        src, res, quality = self.repair(source)
        v = src + res
        score = quality.squeeze(2)
        # La calidad recibe la procedencia solamente como etiqueta en entrenamiento.
        quality_loss = (
            F.softplus(-score[:32]).mean() + 1.35 * F.softplus(score[32:]).mean()
        )
        clean = torch.cat([target, target[:8]], 0)[:, :, 14:].unflatten(2, (13, 4))[
            :, :, :, :3
        ]
        err = v - clean
        chrom = err[:, :, :, :2] - err[:, :, :, 1:]
        return 0.24 * quality_loss + 6 * (
            err.abs().mean()
            + 0.5 * chrom.abs().mean()
            + 0.3 * (err[:, 1:] - err[:, :-1]).abs().mean()
        )

    def forward(self, x):
        ring, shaft = x[:, :, 178:185], x[:, :, 185:192]
        cells = x[:, :, 192:].unflatten(2, (13, 4)) * self.mask
        if self.family % 2:
            # El gradiente de clasificación no puede modificar el restaurador.
            rgb = self.recover(x[:, :, 178:]).detach()
            cells = torch.cat([rgb, cells[:, :, :, 3:]], 3)
        if self.family >= 2:
            # Cociente en escala logarítmica. La proyección se hace antes
            # de llegar a cualquier capa aprendida, también en las referencias.
            common = (ring[:, :, :3] + shaft[:, :, :3]) * 0.5
            ring = torch.cat([ring[:, :, :3] - common, ring[:, :, 3:]], 2)
            shaft = torch.cat([shaft[:, :, :3] - common, shaft[:, :, 3:]], 2)
            cells = torch.cat(
                [cells[:, :, :, :3] - common[:, :, None], cells[:, :, :, 3:]], 3
            )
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

        # Ninguna variable de fecha ni valor futuro entra en la confirmación.
        level, logit, persistence, sigma = self.status(f).unbind(-1)
        cleaned = color + self.memory(f)
        sigma = 0.005 + 0.17 * sigma.sigmoid()
        return level, logit, persistence, sigma, cleaned, f

    def project(self, level, f):
        # Sólo pasado. En una inversión o si falta historia se retiene el nivel.
        d = level.detach()
        prior = torch.cat([d[:, :1].expand(-1, 4), d[:, :-4]], 1)
        rate = (prior.clamp_min(0.005).log() - d.clamp_min(0.005).log()).clamp(0, 4)
        age = torch.arange(d.shape[1], device=d.device)
        rate = rate * (age >= 4) * (d > 0.005)
        decay = d[..., None] * torch.exp(-rate[..., None] * self.horizons)
        neural = d[..., None] + self.predict(f)
        prev = torch.cat([d[:, :1].expand(-1, 2), d[:, :-2]], 1)
        slope = prior - d
        bend = 2 * prev - prior - d
        cues = torch.cat([decay, neural.detach(), torch.stack([d, slope, bend], 2)], 2)
        weight = self.gate(torch.cat([f.detach(), cues], 2)).sigmoid()
        return decay, neural, weight, torch.lerp(decay, neural, weight)


def intervention(x, robust, weights):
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
    # Intervención de luz común en unidades de log densidad. Las etiquetas
    # ópticas intrínsecas permanecen constantes. Mismo sorteo entre ramas.
    shared = slope * torch.randn_like(change) * 0.26 * (torch.rand_like(u) < 0.32)
    cells[:, :, :, :3] = cells[:, :, :, :3] + shared[:, :, None]
    for j in (178, 185):
        y[:, :, j : j + 3] = y[:, :, j : j + 3] + shared
    # Otra copia con una deriva localizada. Para cualquier etiqueta.
    # Mantener los dos primeros tercios para el contraste original.
    if n % 3 == 0:
        last = n // 3
        local = cells[-last:, :, :, :3]
        idx = torch.randint(13, (last,), device=x.device)
        w = (weights[idx] * 3 + F.one_hot(idx, 13)).clamp(0, 1)
        local.add_(change[-last:, :, None, :] * w[:, None, :, None] * 0.27)
    return y


def compression(x, compressed, direct, step):
    # Residuos de códec independientes de la etiqueta de la nueva toma.
    # Transferencia parcial para no borrar la señal de partida.
    idx = (torch.arange(len(x), device=x.device) * 37 + step * 31) % len(direct)
    delta = (compressed[idx] - direct[idx]).clamp(-0.25, 0.25)
    y = x.clone()
    y[:, :, 178:] += delta * torch.linspace(0, 0.55, len(x), device=x.device)[
        :, None, None
    ].roll(step)
    return y


def reconstruct(m, f, target, state, focus):
    level, tail, vote, logits, sigma = m.retrospective(f)
    # La fecha de cruce se clasifica en intervalos de 250 ms o en el estado
    # adicional sin cruce observable. No se convierte esa clase en 10 s.
    k = (1 - state).sum(1).long()
    location = F.cross_entropy(logits, k)
    remain = target - target[:, -1:]
    error = (level - target).abs()
    point = (focus * (error + 0.005 * (sigma.log() + error.detach() / sigma))).mean()
    # Movimiento residual real tras cada instante, incluyendo la cola normal
    # que continúa recuperándose después del 90 %.
    future = (focus * (tail - remain).abs()).mean()
    risk = (
        focus * F.binary_cross_entropy_with_logits(vote, state, reduction="none")
    ).mean()
    shape = F.smooth_l1_loss(
        level[:, 4:] - level[:, :-4], target[:, 4:] - target[:, :-4], beta=0.02
    )
    return 0.55 * location + 9 * point + 6 * future + 1.1 * risk + 4 * shape


def loss(m, x, y):
    level, logit, persist, sigma, clean, f = m(
        intervention(x, 0.6, m.weights) if m.training else x
    )
    decay, neural, weight, hybrid = m.project(level, f)
    target = y[:, 6:44]
    rgb = y[:, 44:].reshape(len(y), 38, 39)
    axis = torch.arange(38, device=x.device) * 0.25 + 0.5
    state = (axis >= y[:, 1:2]).float() * y[:, :1]
    # El estado a la fecha candidata se supervisa en la ventana posterior.
    confirm = m.confirm(f)
    late = 0
    for j, k in enumerate((2, 4)):
        past = state[:, :-k]
        difficult = 1 + 2 * torch.exp(-20 * (target[:, :-k] - 0.10).abs())
        late = (
            late
            + (
                F.binary_cross_entropy_with_logits(
                    confirm[:, k:, j], past, reduction="none"
                )
                * difficult
            ).mean()
        )
    # Confirmación de tres muestras consecutivas al nivel del 90 %, ya observadas.
    sustained = F.pad((target <= 0.10).float().unfold(1, 3, 1).amin(2), (2, 0)) * state
    near = torch.exp(-18 * (target - 0.10).abs())
    focus = 1 + 2 * near

    def bce(out, t):
        return F.binary_cross_entropy_with_logits(out, t, reduction="none")

    classification = ((bce(logit, state) + bce(persist, sustained)) * focus).mean()
    endpoint = bce(logit[:, -1], state[:, -1]).mean()
    residual = (level - target).abs()
    # Riesgo local aproximado por la pérdida de Laplace en una rama
    # desacoplada del residuo. Calibrar cobertura fuera del entrenamiento.
    uncertainty = sigma.log() + residual.detach() / sigma
    present = (focus * (residual + 0.006 * uncertainty)).mean()
    color = F.smooth_l1_loss(clean, rgb, beta=0.06)
    velocity = F.smooth_l1_loss(
        level[:, 4:] - level[:, :-4], target[:, 4:] - target[:, :-4], beta=0.025
    )
    steps = torch.arange(38, device=x.device)[:, None] + torch.tensor(
        [2, 4, 8], device=x.device
    )
    observed = target[:, steps.clamp(max=37)]
    wt = (steps < 38)[None, :, :] * (1 + 2 * torch.exp(-15 * (observed - 0.09).abs()))
    error = (neural - observed).abs()
    # La puerta también aprende en qué casos gana cada proyección.
    better = (((decay - observed).abs() - error.detach()) / 0.012).sigmoid()
    forecast = (
        wt * (error + (hybrid - observed).abs() + 0.06 * (weight - better).square())
    ).sum() / wt.sum()
    contrast = 0
    if m.training:
        a, b, c = logit.chunk(3)
        u, v, _ = state.chunk(3)
        contrast = (F.softplus(0.7 - (a - b) * (u - v)) * (u - v).abs()).mean()
        contrast = contrast + 0.35 * (a.sigmoid() - c.sigmoid()).abs().mean()
    return (
        classification
        + endpoint
        + 12 * present
        + 4 * velocity
        + 4 * color
        + 6 * forecast
        + 1.4 * contrast
        + 0.65 * late
        + reconstruct(m, f, target, state, focus)
    )
