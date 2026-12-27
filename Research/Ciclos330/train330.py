"""Capilar 331–334. Densidad cromática relativa, riesgo ordinal y negativos difíciles."""

import time

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn


def color(x):
    ref = x[:, :, :14].reshape(len(x), 38, 2, 7)
    skin = x[:, :, 14:66].reshape(len(x), 38, 13, 4)
    return torch.cat([ref[:, :, :, :3], skin[:, :, :, :3]], 2)


def replace(x, rgb):
    ref = x[:, :, :14].reshape(len(x), 38, 2, 7)
    skin = x[:, :, 14:66].reshape(len(x), 38, 13, 4)
    return torch.cat(
        [
            torch.cat([rgb[:, :, :2], ref[:, :, :, 3:]], 3).flatten(2),
            torch.cat([rgb[:, :, 2:], skin[:, :, :, 3:]], 3).flatten(2),
            x[:, :, 66:],
        ],
        2,
    )


def warp(x, factor):
    axis = torch.arange(38, device=x.device)
    u = ((axis[None] + 2) / factor[:, None] - 2).clamp(0, 37)
    left = u.long().clamp_max(36)
    i = axis.new_ones(len(x)).cumsum(0) - 1
    return torch.lerp(
        x[i[:, None], left], x[i[:, None], left + 1], (u - left)[:, :, None]
    )


class Block(nn.Module):
    def __init__(self, n, d):
        super().__init__()
        self.body = nn.Sequential(
            nn.GroupNorm(8, n),
            nn.Conv1d(n, n * 2, 3, padding=d, dilation=d, padding_mode="replicate"),
            nn.GLU(1),
        )

    def forward(self, x):
        return x + self.body(x)


class Net(nn.Module):
    def __init__(self, family):
        super().__init__()
        if family not in range(4):
            raise ValueError(family)
        self.family = family
        self.register_buffer("axis", 0.5 + torch.arange(38) * 0.25)
        self.cleaner = nn.Sequential(
            nn.Conv1d(92, 40, 1),
            Block(40, 1),
            Block(40, 3),
            Block(40, 9),
            nn.Conv1d(40, 45, 1),
        )
        if family:
            self.optical = nn.Sequential(nn.Linear(11, 16), nn.SiLU(), nn.Linear(16, 9))
        self.codec = nn.Sequential(
            nn.Conv1d(153 if family else 137, 64, 1),
            *[Block(64, i) for i in (1, 2, 4, 8, 2)],
        )
        self.readout = nn.Linear(192, 3)
        self.confidence = nn.Sequential(nn.Linear(192, 48), nn.SiLU(), nn.Linear(48, 1))
        self.path = nn.Conv1d(64, 2, 1)
        # La última rama no recibe el reloj propuesto. Compara los colores de las
        # últimas doce ventanas en relación a cada uno de los dos testigos.
        self.local = nn.Sequential(nn.Conv1d(104, 32, 1), Block(32, 1), Block(32, 2))
        self.ending = nn.Linear(96, 1)
        self.risk = nn.Sequential(nn.Linear(192, 48), nn.SiLU(), nn.Linear(48, 3))

    def spectrum(self, x, y):
        # El atlas contiene 4 × log(intensidad lineal relativa al reposo), con suelo.
        # Dos contrastes cromáticos independientes de escala y dos referencias.
        density = -y / 4
        r, g, b = density.unbind(-1)
        rg = g - r
        gb = g - b
        witness = torch.stack([rg, gb], -1)
        tissue = witness[:, :, 2:]
        a = tissue - witness[:, :, :1]
        b = tissue - witness[:, :, 1:2]
        quality = x[:, :, 14:66].reshape(len(x), 38, 13, 4)[:, :, :, 3:4]
        offsets = x[:, :, 66:].reshape(len(x), 38, 13, 2)
        delta = torch.diff(b, dim=1, prepend=b[:, :1])
        # Las 13 trayectorias de color tienen ponderaciones distintas en cada ventana.
        features = torch.cat(
            [a * 10, b * 10, (a - b) * 10, delta * 15, offsets * 5, quality], -1
        )
        z = self.optical(features.clamp(-5, 5))
        v = z[..., :8]
        weight = z[..., 8:].softmax(2)
        pooled = (v * weight).sum(2, keepdim=True)
        spread = ((v - pooled).abs() * weight).sum(2)
        return torch.cat([pooled.squeeze(2), spread], -1)

    def forward(self, x):
        y = color(x)
        # Campo total en los dos testigos y en cada zona. Se aprende la diferencia respecto a la toma quieta.
        delta = 0.75 * torch.tanh(
            self.cleaner(x.transpose(1, 2)).transpose(1, 2).reshape_as(y)
        )
        y = y - delta
        x = replace(x, y)
        chrom = y[:, :, :, 1:] - y[:, :, :, :-1]
        cent = chrom - chrom[:, :, 1:2]
        diff = cent - cent[:, :3].mean(1, keepdim=True)
        z = torch.cat([x, cent.flatten(2) * 2, diff[:, :, :, 0] * 3], 2)
        if self.family:
            z = torch.cat([z, self.spectrum(x, y)], 2)
        h = self.codec(z.clamp(-6, 6).transpose(1, 2))
        features = torch.cat([h.mean(2), h[:, :, :6].mean(2), h[:, :, -7:].mean(2)], 1)
        score = self.readout(features)
        confidence = self.confidence(features.detach()).squeeze(1)
        quality = self.risk(features.detach())
        signals = chrom[:, -12:, 2:, :]
        rel = torch.cat(
            [signals - chrom[:, -12:, a : a + 1, :] for a in (0, 1)], dim=-1
        ).flatten(2)
        tail = torch.cat([rel, rel - rel[:, :3].mean(1, keepdim=True)], 2)
        late = self.local((tail * 3).clamp(-6, 6).transpose(1, 2))
        first, last = late[:, :, :4].mean(2), late[:, :, -4:].mean(2)
        evidence = self.ending(torch.cat([first, last, last - first], 1)).squeeze(1)
        residual, loc = self.path(h).unbind(1)
        date = (loc.softmax(1) * self.axis).sum(1)
        lower, upper = (0.05 + F.softplus(score[:, 1:])).unbind(1)
        return (
            score[:, 0],
            date,
            0.1 + 0.1 * residual,
            lower,
            upper,
            loc,
            delta,
            confidence,
            evidence,
            quality,
        )


def loss(out, y, axis, family):
    p, t, r, l, h, loc, _, confidence, evidence, quality = out
    active = y[:, 0]
    ok = y[:, 5]
    truth = y[:, 1]
    prob = F.binary_cross_entropy_with_logits(p, active, reduction="none")
    deficit = F.smooth_l1_loss(
        (r - 0.1) / 0.075, (y[:, 6:44] - 0.1) / 0.075, reduction="none"
    )
    residual = ok * (deficit.mean(1) + deficit[:, -6:].mean(1))
    diff = truth - t
    # Los dos extremos se ajustan por pérdidas de cuantiles en recuperaciones.
    q = (
        0.1 * (diff + l).relu()
        + 0.9 * (-diff - l).relu()
        + 0.9 * (diff - h).relu()
        + 0.1 * (h - diff).relu()
    )
    dist = (-(truth[:, None] - axis).square() / 0.18).softmax(1)
    date = active * (
        0.7 * diff.abs()
        + 0.35 * q
        + 0.14 * F.cross_entropy(loc, dist, reduction="none")
    )
    # Probabilidad operativa de un acierto. Una detención carece de fecha.
    reliable = active * torch.sigmoid((0.5 - diff.detach().abs()) * 12)
    uncertainty = F.binary_cross_entropy_with_logits(
        confidence, reliable, reduction="none"
    )
    # Tres riesgos distintos. Acierto condicional al cruce, T90 de ocho o más y magnitud del error.
    hit, prolonged, magnitude = quality.unbind(-1)
    soft = (0.5 - diff.detach().abs()).mul(16).sigmoid()
    timing = F.binary_cross_entropy_with_logits(hit, soft, reduction="none")
    boundary = F.binary_cross_entropy_with_logits(
        prolonged, (truth >= 8).float(), reduction="none"
    )
    # Cuantil 0,90 del error absoluto condicionado a un cruce real.
    excess = diff.detach().abs() - F.softplus(magnitude)
    absolute = 0.90 * excess.relu() + 0.10 * (-excess).relu()
    last = F.binary_cross_entropy_with_logits(evidence, active, reduction="none")
    extra = 0.0
    if family >= 2:
        # Regla de puntuación ordenada. Compara distribuciones acumuladas, con mayor peso en 8 s.
        cdf = loc.softmax(1).cumsum(1)
        edge = axis + 0.125
        expected = (edge[None, :] >= truth[:, None]).float()
        crps = (
            (cdf - expected).square()
            * (1 + 2 * torch.exp(-((edge - 8) / 0.48).square()))
        ).sum(1) * 0.25
        near = torch.exp(-((truth - 8) / 0.9).square())
        extra = active * (
            0.55 * crps + 0.60 * boundary + near * (0.70 * diff.abs() + 0.30 * boundary)
        )
    if family == 3:
        # Reforzar los errores de los modelos anteriores. La marca nunca llega a forward.
        ctrl = 1.0 - active
        hard = y[:, 52].clamp(0, 1)
        extra = (
            extra
            + 0.32 * ctrl * F.softplus(p + 1.4)
            + hard
            * (
                ctrl * (1.55 * prob + 0.32 * last)
                + active * (boundary + 0.65 * diff.abs())
            )
        )
    return (
        prob
        + extra
        + 0.24 * residual
        + date
        + 0.25 * uncertainty
        + active * (0.27 * timing + 0.30 * boundary + 0.22 * absolute)
        + 0.32 * last
    )


def paired(out, x, n, family):
    # Las primeras 8*n observaciones tienen orden escena por desenlace.
    p, t, r, _, _, _, d, _, evidence, _ = out
    scores = p[: 8 * n].reshape(n, 4, 2)
    clocks = t[: 8 * n].reshape(n, 4, 2)[:, :, 0]
    curves = r[: 8 * n].reshape(n, 4, 2, 38)
    rank = F.softplus(1.6 - scores[:, :, 0] + scores[:, :, 1]).mean()
    worst = F.softplus(1.0 - scores[:, :, 0].amin(1) + scores[:, :, 1].amax(1)).mean()
    stable = F.smooth_l1_loss((clocks - clocks[:, :1]) / 0.45, torch.zeros_like(clocks))
    paths = (curves - curves[:, :1]).abs().mean()
    delta = (scores.sigmoid() - scores[:, :1].sigmoid()).square().mean()
    val = 0.10 * rank + 0.14 * worst + 0.14 * stable + 0.30 * delta + 0.7 * paths
    rgb = color(x[: 8 * n]).reshape(n, 4, 2, 38, 15, 3)
    target = rgb - rgb[:, :1]
    field = d[: 8 * n].reshape_as(target)
    correction = F.smooth_l1_loss(field / 0.075, target / 0.075)
    val = val + 0.30 * correction
    if family >= 2:
        late = evidence[: 8 * n].view(n, 4, 2)
        val = (
            val
            + 0.15 * F.softplus(1.0 - late[:, :, 0] + late[:, :, 1]).mean()
            + 0.08 * F.softplus(late[:, :, 1].amax(1)).mean()
        )
    return val


def diffuse(x, amp):
    # Mezcla local de zonas vecinas con una fase común a la detención y a la recuperación.
    angle = torch.arange(8, device=x.device) * torch.pi / 4
    ring = torch.stack([torch.cos(angle), torch.sin(angle)], 1)
    grid = torch.cat([ring[:1] * 0, 0.78 * ring[::2], 1.49 * ring], 0)
    w = (-3 * (grid[None] - grid[:, None]).square().sum(-1)).softmax(-1)
    rgb = color(x)
    a = rgb[:, :, 2:]
    shift = amp[:, :, :, None] * (w @ a - a)
    return replace(x, torch.cat([rgb[:, :, :2], a + shift], 2))


def uncertainty_loss(out, n, family):
    """La red solo recibe una imagen temporal. El gemelo define el reto, nunca la entrada."""
    p, _t, r, _, _, _, _, confidence, _, _ = out
    score = p[: 8 * n].view(n, 4, 2)
    control = score[:, :, 1].amax(1)
    barrier = (control - 0.25).relu().square().mean()
    dispersion = (score - score[:, :1]).abs().amax(1).mean()
    penalty = 0.062 * barrier + 0.015 * dispersion
    # El déficit más bajo del control debe conservarse bajo toda perturbación.
    tail = r[: 8 * n, -5:].view(n, 4, 2, 5)
    shortfall = (0.10 - tail[:, :, 1]).relu().amax((1, 2))
    penalty = penalty + 0.085 * (shortfall / 0.055).square().mean()
    # El control y su recuperación se distinguen por la señal local tardía.
    diff = tail[:, :, 1].mean(2) - tail[:, :, 0].mean(2)
    penalty = penalty + 0.08 * F.softplus((0.035 - diff) / 0.025).mean()
    if family == 3:
        # Si la perturbación los hace parecer equivalentes, reducir la confianza
        # incluso en el positivo. No premiar por ello al clasificador.
        gap = (score[:, :, 0] - score[:, :, 1]).detach()
        collision = torch.sigmoid(1.0 - gap)
        cp = confidence[: 8 * n].view(n, 4, 2)
        penalty = penalty + 0.42 * (collision * F.softplus(cp[:, :, 0])).mean()
        penalty = penalty + 0.14 * F.softplus(cp[:, :, 1].amax(1)).mean()
    return penalty


def twin_loss(out, truth, family):
    """Recuperaciones corta/larga y detenciones en orden inverso. La fecha de los controles nunca es un objetivo."""
    logit, date, _, _, _, _, _, confidence, ending, quality = out
    p = logit.view(-1, 4)
    t = date.view(-1, 4)[:, :2]
    c = confidence.view(-1, 4)
    delta = t[:, 1] - t[:, 0]
    elapsed = truth[:, 1] - truth[:, 0]
    scale = F.smooth_l1_loss(delta / 0.45, elapsed / 0.45)
    absolute = (t - truth).abs()
    # En una pareja indistinguible, las dos etiquetas opuestas se equilibran.
    active = p[:, :2]
    stopped = p[:, 2:].flip(1)
    separation = active - stopped
    classification = (F.softplus(-active) + F.softplus(stopped)).mean()
    possibility = torch.sigmoid(12 * (0.5 - absolute.detach()))
    if family == 3:
        # No premiar la confianza cuando los dos desenlaces apenas se separan.
        possibility = possibility * torch.sigmoid(separation.detach() - 1.4)
        classification = classification + 0.45 * F.softplus(stopped.amax(1)).mean()
    reliable = F.binary_cross_entropy_with_logits(
        c, torch.cat([possibility, torch.zeros_like(possibility)], 1)
    )
    return (
        0.56 * scale
        + 0.65 * absolute.mean()
        + 0.36 * classification
        + 0.18 * reliable
        + 0.12
        * F.binary_cross_entropy_with_logits(
            quality.view(-1, 4, 3)[:, :2, 1], (truth >= 8).float()
        )
        + 0.12
        * F.binary_cross_entropy_with_logits(
            quality.view(-1, 4, 3)[:, :2, 0], possibility
        )
        + 0.21
        * F.binary_cross_entropy_with_logits(
            ending.view(-1, 4),
            torch.cat([torch.ones_like(possibility), torch.zeros_like(possibility)], 1),
        )
    )


def counterfactual(m, x, t, indices, mask, family):
    views = x[indices]
    original = views[:, :, :, :92]
    compressed = views[:, :, :, 92:184]
    direct = views[:, :, :, 184:]
    # El formato es común a las cuatro películas. Dos réplicas por variante.
    z = torch.where(mask[:, None, None, None] < 0.5, compressed, original)
    if family:
        z = torch.where(
            mask[:, None, None, None] < 1 / 3,
            direct,
            torch.where(mask[:, None, None, None] < 2 / 3, original, compressed),
        )
    out = m(z.flatten(0, 1))
    extra = twin_loss(out, t[indices], family)
    if family == 3:
        li = out[8].view(-1, 4)
        gap = li[:, :2] - li[:, 2:].flip(1)
        extra = (
            extra
            + 0.18 * F.softplus(li[:, 2:].amax(1)).mean()
            + 0.10 * F.softplus(1 - gap).mean()
        )
    return extra


def train(index, data, device, steps=2800, batch=128, limit=320.0):
    start = time.monotonic()
    seed = 330113 + index % 2
    family = index // 2
    torch.manual_seed(seed)
    m = Net(family).to(device)
    x, y, twins, times = data["entrena"]
    xv, yv, vt, vtimes = data["verifica"]
    cubes = y[y[:, 44] >= 0, 44:52].long()
    # Se usa la primera vista histórica y los tres formatos del banco adicional.
    xv = xv[:, :, :92]
    validation = yv[yv[:, 44] >= 0, 44:52].long()
    difficult = torch.where(y[:, 52] > 0)[0]
    rng = torch.Generator(device=device).manual_seed(seed + 170)

    def random(n):
        return torch.rand(n, device=device, generator=rng)

    def sample(maximum, n):
        return torch.randint(maximum, (n,), device=device, generator=rng)

    opt = torch.optim.AdamW(m.parameters(), lr=0.001, fused=device == "cuda")
    lr = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.00135, total_steps=steps, pct_start=0.1
    )
    history = []
    best = float("inf")
    n = batch // 16
    for step in range(1, steps + 1):
        opt.zero_grad(set_to_none=True)
        ids = cubes[sample(len(cubes), n)].flatten()
        remainder = sample(len(y), batch - 8 * n)
        if family == 3:
            remainder = torch.cat([remainder[n:], difficult[sample(len(difficult), n)]])
        indices = torch.cat([ids, remainder])
        original = x[indices, :, :92]
        other = x[indices, :, 92:]
        # Mismo intercambio para ambos desenlaces. La red no ve la pareja.
        swap = random(n * 4).repeat_interleave(2) < 0.5
        swap = torch.cat(
            [swap, torch.zeros(batch - 8 * n, dtype=torch.bool, device=device)]
        )
        a = torch.where(swap[:, None, None], other, original)
        label = y[indices].clone()
        # Una misma deformación temporal para todos los miembros del octeto.
        factor = torch.where(
            random(n) < 0.5, 0.91 + 0.18 * random(n), torch.ones(n, device=device)
        )
        scale = torch.cat(
            [factor.repeat_interleave(8), torch.ones(batch - 8 * n, device=device)]
        )
        # Evitar fabricar cruces posteriores al horizonte de observación.
        scale = torch.where(label[:, 1] * scale > 9.70, torch.ones_like(scale), scale)
        a = warp(a, scale)
        label[:, 6:44] = warp(label[:, 6:44, None], scale).squeeze(-1)
        label[:, 1] *= scale
        u = random(n * 4).repeat_interleave(2)[:, None, None]
        phase = random(n * 4).repeat_interleave(2)[:, None, None] * 6.28
        weight = u * (0.45 + 0.40 * torch.sin(m.axis[None, :, None] * 1.6 + phase))
        a = torch.cat([diffuse(a[: 8 * n], weight), a[8 * n :]])
        out = m(a)
        objective = loss(out, label, m.axis, family).mean()
        objective = (
            objective + paired(out, a, n, family) + uncertainty_loss(out, n, family)
        )
        j = sample(len(twins), n)
        mask = random(n)
        objective = objective + 0.37 * counterfactual(m, twins, times, j, mask, family)
        objective.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        lr.step()
        expired = step % 20 == 0 and time.monotonic() - start > limit
        if step == 1 or step % 100 == 0 or step == steps or expired:
            with torch.no_grad():
                pred = m(xv)
                logits = pred[0][validation].reshape(-1, 4, 2)
                dates = pred[1][validation].reshape(-1, 4, 2)[:, :, 0]
                guard = F.softplus(logits[:, :, 1].amax(1)).mean()
                err = (dates - yv[validation[:, 0], 1, None]).abs().amax(1).mean()
                quartet = (
                    sum(
                        twin_loss(m(vt[:, :, :, sl].flatten(0, 1)), vtimes, 3)
                        for sl in (slice(None, 92), slice(92, 184), slice(184, None))
                    )
                    / 3.0
                )
                # Todas las familias se seleccionan con el mismo objetivo.
                val = (
                    loss(pred, yv, m.axis, 2).mean()
                    + 0.12 * guard
                    + 0.12 * err
                    + 0.15 * quartet
                ).item()
            assert np.isfinite(val + objective.item())
            history.append(
                {"step": step, "verification": val, "loss": objective.item()}
            )
            if val < best:
                selected = step
                best = val
                weights = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in m.state_dict().items()
                }
            if expired:
                break
    return weights, {
        "index": index,
        "seed": seed,
        "family": family,
        "batch": batch,
        "steps": step,
        "selected": selected,
        "history": history,
        "train": len(y),
        "quartetsPerStep": n,
        "trainingQuartets": len(twins),
        "validationQuartets": len(vt),
        "validation": len(yv),
        "octets": len(cubes),
        "validationOctets": len(validation),
    }
