"""Capilar 216. Comparación factorial de contraste emparejado y degradación sintética."""

import time

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn


def local(x):
    # Trece zonas con dos referencias exteriores y dos momentos espaciales por zona.
    ref = x[:, :, :14]
    p = x[:, :, 14:66].unflatten(-1, (13, 4))
    grad = x[:, :, 66:].unflatten(-1, (13, 2))
    r = ref.unflatten(-1, (2, 7))
    a = r[..., :3].mean(2)
    centered = p[..., :3] - a[:, :, None]
    rg = centered[..., 1] - centered[..., 0]
    chroma = torch.stack([rg, centered[..., 1] - centered[..., 2]], -1)
    delta = torch.diff(chroma, dim=1, prepend=chroma[:, :1])
    # El tamaño de gradiente es pequeño al estar expresado en unidades del atlas.
    base = torch.cat([p, centered, chroma, delta, grad * 12], -1)
    return ref, base.clamp(-8, 8), rg


def change(z, amount):
    past = torch.cat([z[:, :1].expand(-1, amount, -1), z[:, :-amount]], 1)
    future = torch.cat([z[:, amount:], z[:, -1:].expand(-1, amount, -1)], 1)
    return torch.cat([z - past, future - z], -1)


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 2
        self.ranking = self.family in (1, 3)
        self.degradation = self.family in (2, 3)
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

    def forward(self, x, aux=False, optical=False):
        ref, localdata, rg = local(x)
        # Evidencia del antes y después para fechar retrospectivamente.
        level = torch.stack(
            [rg.mean(2), rg[:, :, :5].mean(2), rg[:, :, 5:].mean(2)], -1
        )
        z = self.node(localdata)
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
        h = self.norm(self.past(self.embed(ctx))[0])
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
        return (*basic, self.near(f).flatten(), bands)


def proper(m, logits, y):
    truth = (y[:, 0:1] > 0) & (m.axis >= y[:, 1:2])
    index = 38 - truth.sum(1)
    score = (logits.softmax(1)[:, :38].cumsum(1) - truth.float()).square()
    return F.cross_entropy(logits, index) + 5 * score.mean() + 2 * score[:, -1].mean()


def loss(m, x, y):
    return proper(m, m(x), y)


def pair_contrast(logits, pairs):
    """Margen con pesos acotados para pares difíciles. Solo se usa al entrenar."""
    evidence = (
        torch.logsumexp(logits[: 2 * pairs, :38], dim=1) - logits[: 2 * pairs, 38]
    )
    gap = evidence[:pairs] - evidence[pairs:]
    # Aumenta gradualmente el peso de un par cuyo margen aún no alcanza 0,5.
    # Desacoplar los pesos evita ganar reduciendo la dificultad de otros pares.
    w = 0.5 + torch.sigmoid(0.5 - gap.detach())
    return (w * F.softplus(0.5 - gap)).sum() / w.sum()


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


def paired_degradation(batch, generator):
    """Alteraciones sintéticas emparejadas en perfiles. No simulan un códec completo."""
    size, windows, _ = batch.shape
    n = size // 4
    assert size == 4 * n and n > 0

    def draw(*shape):
        z = torch.rand(3 * n, *shape, generator=generator, device=batch.device)
        return torch.cat([z[:n], z], 0)

    # Un brillo continuo compartido por la toma y una desviación por canal y zona.
    rest = 0.28 + 0.46 * draw(1, 1, 1) + 0.16 * (draw(1, 15, 3) - 0.5)
    levels = torch.where(draw(1, 1, 1) < 0.5, 127.0, 255.0)
    amount = (draw(1, 1, 1) < 0.5) * (0.25 + 0.50 * draw(1, 1, 1))
    sample = batch.clone()
    ref = sample[:, :, :14].unflatten(-1, (2, 7))
    tissue = sample[:, :, 14:66].unflatten(-1, (13, 4))
    observed = torch.cat([ref[..., :3], tissue[..., :3]], 2)
    changed = observed.lerp(quantize(observed, rest, levels), amount)
    ref[..., :3] = changed[:, :, :2]
    tissue[..., :3] = changed[:, :, 2:]
    # Una ventana interior recibe entre 10 y 40 % de la anterior. A 30 fps
    # corresponde a la influencia de ~1–3 fotogramas sobre una ventana de 250 ms.
    ix = 1 + (draw() * (windows - 2)).long()
    fraction = (draw(1) < 0.5) * (0.10 + 0.30 * draw(1))
    rows = torch.arange(size, device=batch.device)
    sample[rows, ix] = sample[rows, ix].lerp(sample[rows, ix - 1], fraction)
    return sample


def objective(m, x, y):
    logits, trust, mean, _, near, bands = m(x, aux=True, optical=True)
    value = proper(m, logits, y)
    # La cabeza de suficiencia anticipa dos riesgos para una toma aislada.
    # Por diseño no modifica el extractor ni recibe el tiempo real como entrada.
    err = mean - y[:, 1]
    valid = y[:, 0] > 0
    outcomes = torch.stack([valid & (err.abs() < 0.5), valid & (err.abs() < 1)], 1)
    value = value + 0.65 * F.binary_cross_entropy_with_logits(trust, outcomes.float())
    # La primera mitad contiene n pares de una misma mano, positivo y detención.
    n = len(y) // 4
    if m.ranking:
        value = value + 0.25 * pair_contrast(logits, n)
    delta = y[:, 6:, None] - bands
    tau = delta.new_tensor([0.1, 0.5, 0.9])
    pinball = torch.maximum(tau * delta, (tau - 1) * delta)
    # Solo el subconjunto con curva conocida aporta gradiente de cuantiles.
    mask = y[:, 5:6, None]
    w = 1 + 2 * torch.exp(-((y[:, 6:, None] - 0.1) / 0.08).square())
    optical = (pinball * w * mask).sum() / (3 * (mask * w).sum().clamp(min=1))
    value = (
        value + 5 * optical + 0.35 * F.binary_cross_entropy_with_logits(near, y[:, 4])
    )
    return value


def train(index, data, device, steps=3200, batch=96, limit=200.0):
    start = time.monotonic()
    torch.manual_seed(2160073 + index % 2)
    x, y = data["entrena"]
    model = Net(index).to(device)
    old = torch.nonzero(y[:, 3] == 0).flatten()
    hist = torch.nonzero((y[:, 3] == 0) & (y[:, 2] >= 0)).flatten()
    new = torch.nonzero((y[:, 3] > 0) & (y[:, 2] >= 0)).flatten()
    for pool in [hist, new]:
        j = y[pool, 2].long()
        assert (
            len(pool) > 0
            and torch.all(y[j, 0] == 0)
            and torch.all(y[j, 3] == y[pool, 3])
        )

    generator = torch.Generator(device=device).manual_seed(216302 + index % 2)

    artifacts = torch.Generator(device=device).manual_seed(216702 + index % 2)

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
        pos = torch.cat([sample(hist, batch // 8), sample(new, batch // 8)])
        ids = torch.cat([pos, y[pos, 2].long(), sample(old, batch // 2)])
        frame = x[ids]
        if model.degradation:
            frame = paired_degradation(frame, artifacts)
        score = objective(model, frame, y[ids])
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
        "ranking": model.ranking,
        "degradation": model.degradation,
        "initializationSeed": 2160073 + index % 2,
        "samplingSeed": 216302 + index % 2,
        "augmentationSeed": (216702 + index % 2 if model.degradation else None),
        "parameters": sum(p.numel() for p in model.parameters()),
        "history": history,
        "steps": i,
        "selected": selected,
        "batch": batch,
        "examples": batch * i,
        "train": len(x),
        "validation": len(data["verifica"][0]),
    }
