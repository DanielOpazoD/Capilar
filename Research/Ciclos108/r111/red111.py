"""Dos relojes físicamente acoplados pero con encoders distintos y sin pesos compartidos."""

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
        self.reliability = nn.Sequential(nn.Linear(14, 24), nn.SiLU(), nn.Linear(24, 1))
        self.front = nn.Sequential(
            nn.Linear(134, 96), nn.SiLU(), nn.Linear(96, 64), nn.SiLU()
        )
        self.diffuse = nn.Linear(64, 39)
        self.optics = nn.Sequential(nn.Linear(134, 64), nn.SiLU(), nn.Linear(64, 39))
        self.encoder = nn.Linear(78, 64)
        self.blocks = nn.Sequential(
            *[Left(64, j) for j in (1, 2, 4, 8, 16)], nn.LayerNorm(64)
        )
        self.project = nn.Linear(64, 4)
        self.local = nn.Sequential(nn.Linear(68, 48), nn.SiLU(), nn.Linear(48, 32))
        self.density = nn.GRU(32, 32, batch_first=True)
        self.peak = nn.Linear(32, 1)
        self.twins = nn.Linear(64, 78)
        self.interval = nn.Sequential(nn.Linear(64, 32), nn.SiLU(), nn.Linear(32, 4))
        self.scale = nn.Linear(64, 1)

    def forward(self, x):
        # Excluir los 37 descriptores del lector retrospectivo.
        ring, shaft = x[:, :, 178:185], x[:, :, 185:192]
        cells = x[:, :, 192:].unflatten(2, (13, 4))
        # Segunda vía. Las diferencias de cromaticidad no dependen del
        # estimador de luz de la primera. No usar información posterior.
        diff = cells[:, :, :, 1:3] - cells[:, :, :, :1]
        track = torch.cat((diff, cells[:, :, :, 3:]), 3).flatten(2)
        velocity = F.pad(diff.flatten(2).diff(dim=1), (0, 0, 1, 0))
        seq = self.local(torch.cat((track, velocity, x[:, :, 172:175]), 2))
        state, _ = self.density(seq)
        peak = self.peak(state).squeeze(-1)
        refs = torch.cat((ring, shaft), 2)
        bias = (ring[:, :, 6:7] - shaft[:, :, 6:7]) + (
            shaft[:, :, 3:6] - ring[:, :, 3:6]
        ).mean(2, keepdim=True)
        alpha = (bias + self.reliability(refs)).sigmoid()
        transfer = alpha * ring[:, :, :3] + (1 - alpha) * shaft[:, :, :3]
        relative = cells[:, :, :, :3] - transfer[:, :, None, :]
        chrom = relative[:, :, :, 1:] - relative[:, :, :, :1]
        common = relative - relative.mean(2, keepdim=True)
        local = torch.cat((relative, chrom, common, cells[:, :, :, 3:]), 3)
        # 117 regionales, 14 de referencias, tres de reposo central.
        obs = torch.cat((local.flatten(2), refs, x[:, :, 172:175]), 2)
        local = self.front(obs)
        color = self.diffuse(local)
        noise = self.optics(obs)
        # La proyección usa exclusivamente el color inicial, sin acceder al final.
        early = color[:, :1].detach()
        along = (noise * early).sum(2, keepdim=True) / (
            0.02 + early.square().sum(2, keepdim=True)
        )
        hint = (
            (noise - along * early).detach()
            if self.family % 2
            else torch.zeros_like(noise)
        )
        v = self.encoder(torch.cat([color, hint], 2))
        f = self.blocks(v)
        vote, dep, delay, unc = self.project(f).unbind(2)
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
        )


def erase(x):
    # Simular un canal con contraste atenuado. Se aplica a toda la toma
    # y a sus referencias. No se pretende emular la curva de una cámara.
    b = len(x)
    which = torch.randint(3, (b, 1), device=x.device)
    scale = torch.rand((b, 1), device=x.device) * 0.35
    active = torch.rand((b, 1), device=x.device) < 0.30
    one = torch.arange(3, device=x.device)[None, :] == which
    gain = torch.where(one & active, scale, 1.0)[:, None, :]
    y = x.clone()
    for start in (178, 185):
        y[:, :, start : start + 3] = x[:, :, start : start + 3] * gain
        y[:, :, start + 3 : start + 6] = x[:, :, start + 3 : start + 6] * gain
    cells = y[:, :, 192:].unflatten(2, (13, 4))
    cells[:, :, :, :3] = cells[:, :, :, :3] * gain[:, :, None, :]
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
    ) = m(erase(x) if m.training and m.family >= 2 else x)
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
    observed = baseline.detach()
    residual = F.smooth_l1_loss(noise, observed - clean, beta=0.1)
    consistency = F.smooth_l1_loss(noise + c, observed, beta=0.1)
    return (
        learn.mean() * 1.8
        + residual
        + consistency
        + 2 * term.mean()
        + term[:, -1].mean()
        + 3 * time.mean()
        + scale
        + 1.0 * clock
        + 4 * ((target - d).abs() * w).mean()
        + 3 * F.smooth_l1_loss(c, clean, beta=0.09)
        + aux
    )
