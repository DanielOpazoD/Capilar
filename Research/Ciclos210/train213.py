"""Relojes especializados, contexto posterior y reconstrucción cromática robusta."""

import time
import torch
from torch import nn
import torch.nn.functional as F
import numpy as np


def smooth(x, length):
    y = x.transpose(1, 2)
    return F.avg_pool1d(y, length, 1, length // 2, count_include_pad=False).transpose(
        1, 2
    )


def local(x, adaptive):
    # Trece zonas con dos referencias exteriores y dos momentos espaciales por zona.
    ref = x[:, :, :14]
    p = x[:, :, 14:66].unflatten(-1, (13, 4))
    grad = x[:, :, 66:].unflatten(-1, (13, 2))
    r = ref.unflatten(-1, (2, 7))
    if adaptive:
        # Ajustar por canal la influencia de cada referencia según ruido y seguimiento.
        weight = (0.15 + r[..., 6:7].clamp(0, 1)) / (0.04 + r[..., 3:6].abs())
        a = (r[..., :3] * weight).sum(2) / weight.sum(2)
    else:
        a = r[..., :3].mean(2)
    centered = p[..., :3] - a[:, :, None]
    rg = centered[..., 1] - centered[..., 0]
    chroma = torch.stack([rg, centered[..., 1] - centered[..., 2]], -1)
    delta = torch.diff(chroma, dim=1, prepend=chroma[:, :1])
    # El tamaño de gradiente es pequeño al estar expresado en unidades del atlas.
    base = torch.cat([p, centered, chroma, delta, grad * 12], -1)
    return ref, base.clamp(-8, 8), rg


def stabilize(x):
    # Densidad logarítmica relativa al reposo. Quitar primero el cambio de cámara.
    ref = x[:, :, :14].unflatten(-1, (2, 7))
    p = x[:, :, 14:66].unflatten(-1, (13, 4))
    weight = (0.1 + ref[..., 6:7].clamp(0, 1)) / (0.04 + ref[..., 3:6].abs())
    lamp = (weight * ref[..., :3]).sum(2) / weight.sum(2)
    rgb = p[..., :3] - lamp[:, :, None]
    # Limitar impulsos cromáticos aislados preservando los cambios compartidos.
    left = torch.cat([rgb[:, :1], rgb[:, :-1]], 1)
    right = torch.cat([rgb[:, 1:], rgb[:, -1:]], 1)
    residual = rgb - 0.5 * (left + right)
    common = residual.median(2, keepdim=True).values
    noise = residual - common
    spread = noise.abs().median(2, keepdim=True).values
    cap = 0.012 + 1.8 * spread + 0.25 * (right - left).abs()
    restored = rgb - noise + cap * torch.tanh(noise / cap)
    return restored, noise, spread


def change(z, amount):
    past = torch.cat([z[:, :1].expand(-1, amount, -1), z[:, :-amount]], 1)
    future = torch.cat([z[:, amount:], z[:, -1:].expand(-1, amount, -1)], 1)
    return torch.cat([z - past, future - z], -1)


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 2
        self.pool = self.family % 2 == 1
        self.k = 2 if self.family >= 2 else 1
        self.focus = self.family >= 2
        self.residual = nn.Sequential(nn.Linear(144, 48), nn.SiLU(), nn.Linear(48, 3))
        self.near = nn.Sequential(nn.Linear(144 * 4, 48), nn.SiLU(), nn.Linear(48, 1))
        self.register_buffer("axis", torch.arange(38) * 0.25 + 0.5)
        self.node = nn.Sequential(
            nn.Linear(18 if self.pool else 13, 36),
            nn.SiLU(),
            nn.Linear(36, 24),
            nn.SiLU(),
        )
        if self.pool:
            self.importance = nn.Linear(24, 1)
        self.embed = nn.Sequential(
            nn.Linear(4 * 24 + 15 + 12, 96), nn.SiLU(), nn.Dropout(0.08)
        )
        self.past = nn.GRU(
            96, 72, 2, batch_first=True, bidirectional=True, dropout=0.12
        )
        self.norm = nn.LayerNorm(144)
        self.date = nn.Sequential(nn.Linear(144, 64), nn.SiLU(), nn.Linear(64, self.k))
        self.trajectory = nn.Sequential(
            nn.Linear(144 * 4, 64), nn.SiLU(), nn.Linear(64, self.k + 1)
        )
        self.trust = nn.Sequential(
            nn.Linear(144 * 4 + 5, 64), nn.SiLU(), nn.Linear(64, 2)
        )

    def forward(self, x, aux=False, optical=False, training_parts=False):
        ref, localdata, rg = local(x, self.pool)
        if self.pool:
            rgb, noise, spread = stabilize(x)
            rg = rgb[..., 1] - rgb[..., 0]
            side = torch.cat(
                [
                    rgb,
                    (noise[..., 1] - noise[..., 0])[..., None],
                    spread.mean(-1, keepdim=True).expand(-1, -1, 13, -1),
                ],
                -1,
            )
            localdata = torch.cat([localdata, side.clamp(-8, 8)], -1)
        # Evidencia del antes y después para fechar retrospectivamente.
        level = torch.stack(
            [rg.mean(2), rg[:, :, :5].mean(2), rg[:, :, 5:].mean(2)], -1
        )
        z = self.node(localdata)
        summary = (self.importance(z).softmax(2) * z).sum(2) if self.pool else z.mean(2)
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
        # La trayectoria temprana, intermedia y tardía gobierna la mezcla por toma.
        f = torch.cat(
            [h[:, :10].mean(1), h[:, 10:23].mean(1), h[:, 23:].mean(1), h[:, -1]], 1
        )
        v = self.trajectory(f)
        gate = v[:, :1]
        scores = self.date(h)
        if self.focus:
            # Ventana de solapamiento alrededor de 4,5 s. Ninguna fecha prohibida.
            prior = (4.5 - (self.axis - 0.125)) / 0.85
            scores = scores + F.logsigmoid(torch.stack([prior, -prior], 1))
        heads = scores.log_softmax(1)
        timing = torch.logsumexp(heads + v[:, None, 1:].log_softmax(-1), -1)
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
        result = (*basic, self.near(f).flatten(), bands)
        if training_parts:
            return (*result, v[:, 1:], heads)
        return result


def proper(m, logits, y):
    truth = (y[:, 0:1] > 0) & (m.axis >= y[:, 1:2])
    index = 38 - truth.sum(1)
    score = (logits.softmax(1)[:, :38].cumsum(1) - truth.float()).square()
    return F.cross_entropy(logits, index) + 5 * score.mean() + 2 * score[:, -1].mean()


def loss(m, x, y):
    return proper(m, m(x), y)


def objective(m, x, y):
    logits, trust, mean, var, near, bands, mixing, heads = m(
        x, aux=True, optical=True, training_parts=True
    )
    value = proper(m, logits, y)
    # La cabeza de suficiencia anticipa dos riesgos para una toma aislada.
    # Por diseño no modifica el extractor ni recibe el tiempo real como entrada.
    err = mean - y[:, 1]
    valid = y[:, 0] > 0
    outcomes = torch.stack([valid & (err.abs() < 0.5), valid & (err.abs() < 1)], 1)
    value = value + 0.65 * F.binary_cross_entropy_with_logits(trust, outcomes.float())
    # La primera mitad contiene n pares de una misma mano, positivo y detención.
    n = len(y) // 4
    odds = torch.logsumexp(logits[: 2 * n, :38], dim=1)
    ranking = F.softplus(0.5 - odds[:n] + odds[n:]).mean()
    delta = y[:, 6:, None] - bands
    tau = delta.new_tensor([0.1, 0.5, 0.9])
    pinball = torch.maximum(tau * delta, (tau - 1) * delta)
    # Solo el subconjunto con curva conocida aporta gradiente de cuantiles.
    mask = y[:, 5:6, None]
    w = 1 + 2 * torch.exp(-((y[:, 6:, None] - 0.1) / 0.08).square())
    optical = (pinball * w * mask).sum() / (3 * (mask * w).sum().clamp(min=1))
    # Mismas pérdidas de cruce y control en los cuatro brazos.
    value = (
        value
        + 0.25 * ranking
        + 5 * optical
        + 0.35 * F.binary_cross_entropy_with_logits(near, y[:, 4])
    )
    if m.focus:
        w = ((4.5 - y[:, 1]) / 0.55).sigmoid()
        target = torch.stack([w, 1 - w], 1)
        j = (m.axis < y[:, 1:2]).sum(1).clamp(max=37)
        dates = heads[torch.arange(len(y), device=y.device), j]
        supervised = -(target * (mixing.log_softmax(1) + 0.30 * dates)).sum(1)
        value = value + 0.45 * (supervised * valid).sum() / valid.sum().clamp(min=1)
    return value


def train(index, data, device, steps=3200, batch=96, limit=200.0):
    start = time.monotonic()
    torch.manual_seed(2130073 + index % 2)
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

    generator = torch.Generator(device=device).manual_seed(213302 + index % 2)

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
        score = objective(model, x[ids], y[ids])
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
                dict(
                    step=i,
                    seconds=time.monotonic() - start,
                    loss=average,
                    verification=value,
                )
            )
            if time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        channels=x.shape[2],
        family=index // 2,
        parameters=sum(p.numel() for p in model.parameters()),
        history=history,
        steps=i,
        selected=selected,
        batch=batch,
        examples=batch * i,
        train=len(x),
        validation=len(data["verifica"][0]),
    )
