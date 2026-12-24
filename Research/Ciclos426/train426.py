"""Tiempos emparejados en el mismo tejido. La red solo ve una toma."""

import time

import torch
from torch import nn
from torch.nn import functional as F


class Context(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.op = nn.Sequential(
            nn.GroupNorm(8, 64),
            nn.Conv1d(64, 128, 3, dilation=d, padding=d),
            nn.GLU(dim=1),
            nn.Dropout(0.12),
            nn.Conv1d(64, 64, 1),
        )

    def forward(self, x):
        return x + self.op(x)


class Boundary(nn.Module):
    """Vía separada que recibe observaciones, nunca los resultados del reloj."""

    def __init__(self):
        super().__init__()
        self.path = nn.Sequential(nn.Linear(124, 64), nn.SiLU())
        self.blocks = nn.Sequential(*(Context(d) for d in (1, 3, 6)))
        self.readout = nn.Sequential(
            nn.Linear(64 * 4, 96), nn.SiLU(), nn.Dropout(0.16), nn.Linear(96, 4)
        )

    def forward(self, z):
        h = self.blocks(self.path(z).transpose(1, 2)).transpose(1, 2)
        # Antes, alrededor y después del segundo ocho, junto con el cambio tardío.
        pre = h[:, 20:28].mean(1)
        post = h[:, 33:].mean(1)
        return self.readout(
            torch.cat((h.mean(1), h[:, 28:33].mean(1), post, post - pre), 1)
        )


class Model(nn.Module):
    def __init__(self, local, specialist):
        super().__init__()
        self.boundary = Boundary()
        self.local = local
        self.specialist = specialist
        self.register_buffer("center", torch.zeros(124))
        self.register_buffer("scale", torch.ones(124))
        self.register_buffer("bins", torch.arange(38) * 0.25 + 0.5)
        self.features = nn.Sequential(nn.Linear(124, 64), nn.SiLU(), nn.Linear(64, 64))
        self.stack = nn.Sequential(*(Context(d) for d in (1, 2, 4, 8, 1)))
        self.attention = nn.Linear(64, 2)
        self.context = nn.Sequential(
            nn.Linear(64 * 4, 96),
            nn.SiLU(),
            nn.Dropout(0.18),
            nn.Linear(96, 48),
            nn.SiLU(),
        )
        self.global_head = nn.Linear(48, 41)
        self.alternate = nn.Linear(48, 41)
        self.gate = nn.Linear(48, 1)
        # Dos salidas exteriores, siete celdas en 7–8,5 s y una clase sin cruce.
        self.near = nn.Sequential(
            nn.Linear(64 * 4 + 48, 96), nn.SiLU(), nn.Dropout(0.18), nn.Linear(96, 10)
        )
        self.signal = nn.Sequential(nn.Linear(64 + 48, 32), nn.SiLU(), nn.Linear(32, 3))

        # Dos lecturas diferentes de una misma representación temporal.
        self.speed = nn.Sequential(nn.Linear(64, 32), nn.SiLU(), nn.Linear(32, 2))
        self.residual = nn.Sequential(
            nn.Linear(64 + 48, 32), nn.SiLU(), nn.Linear(32, 1)
        )

        # Un mismo observador local para los trece puntos, con evidencia temporal propia.
        self.zone = nn.Sequential(
            nn.Linear(12, 32), nn.SiLU(), nn.Linear(32, 16), nn.SiLU(), nn.Linear(16, 1)
        )

    def spatial(self, z):
        local = torch.stack([z[:, :, 36:49], z[:, :, 80:93]], 3)
        summaries = [
            local[:, start:end].mean(1)
            for start, end in ((0, 6), (10, 18), (22, 27), (27, 31), (31, 34), (34, 38))
        ]
        return self.zone(torch.cat(summaries, 2)).squeeze(-1)

    def forward(self, x):
        z = ((x - self.center) / self.scale).clamp(-5, 5)
        if not self.local:
            z = torch.cat((z[:, :, :108], torch.zeros_like(z[:, :, 108:])), 2)
        h = self.stack(self.features(z).transpose(1, 2)).transpose(1, 2)
        a = self.attention(h).softmax(1).transpose(1, 2) @ h
        c = self.context(torch.cat([a.flatten(1), h.mean(1), h[:, -4:].mean(1)], 1))
        g = self.global_head(c)
        route = self.gate(c)
        alt = self.alternate(c)
        experts = torch.stack([g[:, 3:], alt[:, 3:]], 1)
        g = torch.lerp(g, alt, route.sigmoid())
        s = self.signal(torch.cat([h, c[:, None, :].expand(-1, 38, -1)], 2))
        # Especialización por densidad, evitando promediar dos tiempos incompatibles.
        conditional = experts + s[:, None, :, 0]
        weights = torch.cat([-route, route], 1).log_softmax(1)
        base = (conditional.log_softmax(2) + weights[:, :, None]).logsumexp(1)
        # Ventanas de 6 a 9,75 s. Conservar el cambio tardío a ambos lados de 8 s.
        segments = h[:, 22:38].reshape(len(h), 4, 4, 64).mean(2)
        region = self.near(torch.cat((segments.flatten(1), c), 1))
        v = self.speed(h)
        # La salida de velocidad se ancla a 7 s y conserva supervisión diferencial.
        relative = v[:, :, 0].mean(1, keepdim=True)
        slope = v[:, :, 1]
        gap = self.residual(
            torch.cat([h, c[:, None, :].expand(-1, 38, -1)], 2)
        ).squeeze(2)
        return (
            g[:, :3],
            base,
            s[:, :, 1].sigmoid(),
            route,
            s[:, :, 2],
            self.boundary(z),
            conditional.flatten(1),
            region,
            relative,
            slope,
            gap,
            self.spatial(z),
        )


def paired_loss(relative, target):
    """Tres pares por escena. Las diferencias se expresan en segundos."""
    tm = relative.reshape(-1, 3)
    truth = target.reshape(-1, 3)

    def gaps(q):
        return torch.cat([q[:, 1:] - q[:, :-1], q[:, 2:] - q[:, :1]], 1)

    dt = gaps(tm)
    goal = gaps(truth)
    return 0.4 * F.softplus((0.25 - dt) / 0.25).mean() + F.smooth_l1_loss(
        dt, goal, beta=0.35
    )


def shape_loss(logits, bins):
    # Igual tiempo con perfiles distintos. Igualar distribuciones, sin exigir la misma pendiente.
    p = logits.softmax(1).reshape(-1, 2, 38)
    difference = p[:, 0] - p[:, 1]
    return (difference @ bins).abs().mean() + 0.25 * difference.cumsum(1).abs().sum(
        1
    ).mean()


def residual_loss(pred, d, valid):
    # Exceso de déficit sobre el 10 %, en puntos porcentuales, centrado en el cruce.
    target = ((d - 0.10) * 100).clamp(-6, 6)
    near = (target.abs() < 6).float() + 0.15
    loss = F.smooth_l1_loss(pred, target, beta=0.6, reduction="none")
    return (loss * near * valid[:, None]).sum() / (
        near * valid[:, None]
    ).sum().clamp_min(1)


def order_loss(gap, d, paired):
    """Si el control conserva más déficit, mantener esa dirección en la predicción."""

    def difference(v):
        return v[paired : 2 * paired, 22:] - v[:paired, 22:]

    true = (100 * difference(d)).clamp(0, 6)
    signed = difference(gap)
    # Dejar libres las ventanas anteriores a la separación de las dos curvas.
    weight = (true / 2).clamp(0, 1)
    return (F.softplus(0.5 * true - signed) * weight).sum() / weight.sum().clamp_min(1)


def spatial_loss(zones, x, d, paired):
    """Aprender orden local con señal independiente del tiempo absoluto y del codec."""
    a = x[:, :, 36:49]
    tail = a[:, -4:]
    n = paired
    observed = tail[n : n * 2].mean(1) - tail[:n].mean(1)
    noise = tail.std(1)
    # Los puntos que apenas se distinguen no reciben etiqueta local de orden.
    reliable = (observed / (noise[:n] + noise[n : n * 2] + 0.025)).clamp(0, 1)
    true = (d[n : 2 * n, -4:].mean(1) - d[:n, -4:].mean(1)).clamp(0, 0.08) * 30
    weight = reliable * true[:, None]
    delta = zones[:n] - zones[n : 2 * n]
    rank = (F.softplus(1 - delta) * weight).sum() / weight.sum().clamp_min(1)
    return rank + 0.4 * (F.softplus(-zones[:n]) + F.softplus(zones[n : 2 * n])).mean()


def crossing_loss(cls, gap, n):
    """Exigir lados opuestos además de ordenar. Penalizar aceptar ambos."""
    score = cls[:, 2] - cls[:, :2].logsumexp(1)
    pos, neg = score[:n], score[n : n * 2]
    dual = pos.sigmoid() * neg.sigmoid()
    tail = gap[: 2 * n, -2:].mean(1)
    # Un control puede terminar a 0,1 puntos de la frontera.
    term = F.softplus(tail[:n]) + F.softplus(-tail[n:])
    return (
        F.softplus(0.7 - pos) + 1.25 * F.softplus(0.7 + neg) + dual + 0.4 * term
    ).mean()


def restore_loss(cls, gap, logits, y):
    """Reconstruir desde CRF 28 el déficit y el tiempo de CRF 18 si es fiable."""
    # La rama de referencia no recibe gradiente imitándose a sí misma.
    sl = slice(80, 112, 2)
    low = slice(81, 112, 2)
    high = cls[sl].detach().softmax(1)
    yes = (y[sl, 0] > 0).float()
    support = (high[:, 2] * yes + high[:, 1] * (1 - yes)).square()
    p = cls[low].log_softmax(1)
    event = F.kl_div(p, high, reduction="none").sum(1)
    teacher = gap[sl, 22:].detach()
    truth = ((y[sl, 25:41] - 0.1) * 100).clamp(-6, 6)
    conf = 1 / (1 + (teacher - truth).abs())
    color = F.smooth_l1_loss(gap[low, 22:], teacher, beta=0.6, reduction="none")
    cdf = logits.softmax(1).cumsum(1)
    distance = (cdf[sl].detach() - cdf[low]).square().sum(1) * 0.25
    return (support * (event + yes * distance) + (color * conf).mean(1)).mean()


def objective(net, x, y, paired=0, ranking=False, arm=0):
    t, stop, double = y[:, :3].unbind(1)
    d = y[:, 3:41]
    (
        cls,
        logits,
        p,
        route,
        change,
        side,
        experts,
        region,
        relative,
        slope,
        gap,
        zones,
    ) = net(x)
    hit = (t > 0).float()
    group = (stop + 2 * hit).long()
    ce = F.cross_entropy(cls, group, reduction="none")
    density = (-0.5 * ((t[:, None] - net.bins) / 0.25) ** 2).softmax(1)
    timing = -(density * logits.log_softmax(1)).sum(1)
    cdf = logits.softmax(1).cumsum(1)
    # Pérdida de probabilidad acumulada. Conservar explícitamente el lado de 8 s.
    crps = ((cdf - (net.bins >= t[:, None]).float()) ** 2).sum(1) * 0.25
    border = (cdf[:, 29] - (t < 8).float()).square()
    residual = F.smooth_l1_loss(p, d, beta=0.025, reduction="none")
    tail = (p[:, 30] - p[:, -2:].mean(1)) - (d[:, 30] - d[:, -2:].mean(1))
    curve = 5 * residual.mean(1) + 14 * residual[:, 25:].mean(1) + 6 * tail.abs()
    family = F.binary_cross_entropy_with_logits(route[:, 0], double, reduction="none")
    weight = 1 + 0.50 * (t >= 6).float() + 0.35 * stop
    cost = (
        1.45 * ce + (hit + stop) * curve + hit * (timing + 1.6 * crps + 1.25 * border)
    )
    observed = (net.bins >= t[:, None]).float() * hit[:, None]
    # Una meseta al 89 % sigue siendo negativa durante todo el seguimiento.
    ordinal_loss = F.binary_cross_entropy_with_logits(
        change, observed, reduction="none"
    )
    late = ordinal_loss[:, 22:].mean(1)
    consistency = (change.sigmoid() - cls.softmax(1)[:, 2, None] * cdf).square().mean(1)
    cost = cost + 1.4 * late + 0.5 * ordinal_loss.mean(1) + 1.5 * consistency
    # La última clase tiene que superar tanto a la recuperación corta como al control.
    target = group + (t >= 8).long()
    loss_side = F.cross_entropy(side, target, reduction="none")
    cost = cost + 1.8 * loss_side
    if paired and net.specialist:
        # Entrenar la categoría sin cruce incluso en detenciones casi completas.
        band = (t >= 7) & (t <= 8.5)
        bin_id = (1 + torch.round((t - 7) * 4)).long().clamp(1, 7)
        target_id = torch.where(
            t <= 0, 9, torch.where(t < 7, 0, torch.where(t > 8.5, 8, bin_id))
        )
        near_loss = F.cross_entropy(region, target_id, reduction="none")
        late_logits = region[:, :9].logsumexp(1) - region[:, 9]
        discrimination = F.softplus(
            1 - late_logits[:paired] + late_logits[paired : 2 * paired]
        )
        cost = cost + (0.45 + band.float() * 1.25 + stop * 0.65) * near_loss
        cost = (
            cost
            + discrimination.mean() * 0.65
            + band.float() * (0.8 * crps + 0.65 * border)
        )
    if paired:
        independent = experts.reshape(len(y), 2, 38)
        chosen = independent[torch.arange(len(y), device=y.device), double.long()]
        dedicated = -(density * chosen.log_softmax(1)).sum(1)
        cost = cost + hit * (0.38 + 0.45 * double) * dedicated + 0.45 * family
    loss = (weight * cost).sum() / weight.sum()
    if paired:
        loss = loss + 0.35 * family.mean()
        if ranking:
            # Los primeros segmentos son recuperaciones y sus controles emparejados.
            margin = cls[:, 2] - cls[:, :2].logsumexp(1)
            diff = margin[:paired] - margin[paired : 2 * paired]
            side_gap = side[:paired, 2:].logsumexp(1) - side[:paired, :2].logsumexp(1)
            neg = side[paired : 2 * paired, 2:].logsumexp(1) - side[
                paired : 2 * paired, :2
            ].logsumexp(1)
            loss = (
                loss
                + 0.8 * F.softplus(1 - diff).mean()
                + 0.55 * F.softplus(1 - side_gap + neg).mean()
            )
    # La velocidad local usa solo diferencias de déficit. El reloj absoluto conserva la pérdida de densidad.
    vtarget = ((d[:, :-1] - d[:, 1:]) * 100).clamp(-10, 10)
    vel = F.smooth_l1_loss(slope[:, 1:], vtarget, beta=0.25, reduction="none")
    loss = loss + 0.50 * (vel.mean(1) * (hit + stop)).mean()
    # Mismo criterio de selección en los cuatro brazos y en todas las semillas.
    absolute = relative.flatten() + 7
    loss = loss + 1.6 * (
        hit * F.smooth_l1_loss(absolute, t, beta=0.32, reduction="none")
    ).sum() / hit.sum().clamp_min(1)
    loss = loss + 0.6 * residual_loss(gap, d, hit + stop)
    if paired:
        loss = loss + 1.25 * paired_loss(absolute[-36:], t[-36:])
        # Proteger la sensibilidad del reloj completo pese a la invariancia de forma.
        means = logits.softmax(1) @ net.bins
        loss = loss + 0.55 * paired_loss(means[-36:], t[-36:])
        loss = loss + 0.22 * shape_loss(logits[-60:-36], net.bins)
        loss = (
            loss
            + 0.8 * order_loss(gap, d, paired)
            + 0.35 * spatial_loss(zones, x, d, paired)
        )
        if arm & 1:
            loss = loss + 0.9 * crossing_loss(cls, gap, paired)
        if arm & 2:
            loss = loss + 1.6 * restore_loss(cls, gap, logits, y)
    return loss


def train(index, data, device, steps, batch, limit):
    torch.manual_seed(42601 + index % 4)
    local = True
    specialist = True
    arm = index // 4
    model = Model(local, specialist).to(device)
    x, y = data["entrena"]
    model.center.copy_(x.mean((0, 1)))
    model.scale.copy_(x.std((0, 1)).clamp_min(0.005))
    starts = torch.where(y[:, -2] == 0)[0]
    triples = starts[:, None] + torch.arange(3, device=device)[None, :]
    assert len(starts) > 0 and torch.all(
        y[triples, -2] == torch.arange(3, device=device)[None, :]
    )
    assert torch.all(torch.diff(y[triples, 0], dim=1) > 0)
    anchors = torch.where((y[:, 0] > 0) & (y[:, -1] >= 0))[0]
    mates = y[anchors, -1].long()
    assert (
        len(anchors) > 0
        and (y[mates, 1] == 1).all()
        and (y[mates, -1] == anchors).all()
    )
    hill = torch.where((y[:, 42] >= 0) & (y[:, 2] == 0))[0]
    forms = torch.stack((hill, y[hill, 42].long()), 1)
    assert len(hill) > 0 and (y[forms[:, 0], 0] == y[forms[:, 1], 0]).all()
    assert (y[forms[:, 1], 2] == 1).all() and (y[forms[:, 1], 42] == hill).all()
    paired = 40
    assert batch == 192
    left = torch.where(y[:, 41] >= 0)[0][::2]
    copies = torch.stack([left, y[left, 41].long()], 1)
    assert len(copies) == 768 and torch.equal(y[left, :41], y[copies[:, 1], :41])
    assert torch.equal(y[copies[:, 1], 41].long(), left)
    narrow = anchors[(y[anchors, 0] >= 7) & (y[anchors, 0] <= 8.5)]
    assert len(narrow) > 0
    opt = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.025)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        opt, 0.001, total_steps=steps, pct_start=0.10
    )
    trace = []
    begin = time.monotonic()
    best = float("inf")
    state = None
    for i in range(1, steps + 1):
        model.train()
        r = torch.randint(len(anchors), (paired,), device=device)
        if specialist:
            focus = narrow[torch.randint(len(narrow), (paired // 2,), device=device)]
            first = torch.cat((focus, anchors[r[paired // 2 :]]))
            second = y[first, -1].long()
        else:
            first, second = anchors[r], mates[r]
        ids = torch.cat(
            (
                first,
                second,
                copies[torch.randint(len(copies), (16,), device=device)].flatten(),
                torch.randint(len(x), (batch - 2 * paired - 60 - 32,), device=device),
                forms[torch.randint(len(forms), (12,), device=device)].flatten(),
                triples[torch.randint(len(triples), (12,), device=device)].flatten(),
            )
        )
        opt.zero_grad(set_to_none=True)
        loss = objective(model, x[ids], y[ids], paired, True, arm)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        schedule.step()
        if i % 100 == 0 or i == steps:
            model.eval()
            with torch.no_grad():
                vx, vy = data["verifica"]
                dev = sum(
                    len(a) * objective(model, a, b).item()
                    for a, b in zip(vx.split(150), vy.split(150))
                ) / len(vx)
            trace.append([i, loss.item(), dev])
            if dev < best:
                best = dev
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
                }
            if time.monotonic() - begin > limit:
                break
    assert state is not None
    return state, {
        "index": index,
        "arm": arm,
        "batch": batch,
        "steps": i,
        "local": local,
        "specialist": specialist,
        "minimum": best,
        "trace": trace,
    }
