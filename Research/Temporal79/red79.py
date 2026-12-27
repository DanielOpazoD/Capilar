"""T90 condicional, riesgo de no cruce y reloj residual en el atlas de 13 zonas."""

import torch
from torch import nn
from torch.nn import functional as F

FAMILIES = ("general", "lento", "censurado")
VIEWS = tuple(f"{v}-{i}" for i in range(3) for v in ("falange", "anillo", "densidad"))
K = 13


def adjacency():
    angle = torch.arange(8) * (torch.pi / 4)
    ring = torch.stack([angle.cos(), angle.sin()], 1)
    xy = torch.cat([torch.zeros(1, 2), ring[::2] * 0.78, ring * 1.49])
    # Atlas 67. El propio nodo se excluye de su referencia local.
    return (-torch.cdist(xy, xy).square() / 0.64 - 100 * torch.eye(13)).softmax(-1)


def camera(x, grid):
    """Aproximación en RGB agregado, por sexteto. La cámara a píxel se mide aparte."""
    n = len(x) // 6

    def rnd(k=1):
        return torch.rand(n, 1, 1, k, device=x.device).repeat_interleave(6, 0)

    exposure = (0.78 + rnd() * 0.54) * (0.9 + rnd(3) * 0.23)
    gamma = 0.86 + 0.3 * rnd()
    ae = (rnd() - 0.5) * 0.09 + (rnd(3) - 0.5) * 0.035
    gain = 1 + ae * (1 - torch.exp(-grid[None, :, None, None] / (0.3 + 2 * rnd())))
    base = x[..., 12:15]

    def sensor(z):
        return (255 * exposure * (z.clamp_min(0.1) / 255).pow(gamma)).clamp_max(255)

    ref = sensor(base)
    cc = [sensor((base + u) * gain) - ref for u in x[..., :12].chunk(4, -1)]
    x = x.clone()
    x[..., :15] = torch.cat([*cc, ref], -1)
    c, _, s, _ = cc
    log = 240 * torch.log((ref + 14 + c) / (ref + 14 + s))
    x[..., 18:20] = log[..., 1:] - log[..., :1]
    return x


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.view = index // 3 % 3
        self.kind = index % 3
        self.spatial = index // 9
        self.full = True
        self.register_buffer("grid", 0.5 + 0.25 * torch.arange(38))
        self.register_buffer("graph", adjacency())
        self.embed = nn.Sequential(
            nn.Linear(32, 48), nn.LayerNorm(48), nn.SiLU(), nn.Linear(48, 24), nn.SiLU()
        )
        if self.spatial:
            self.update = nn.Sequential(nn.Linear(96, 24), nn.LayerNorm(24), nn.SiLU())
        self.local = nn.Linear(24, 2)
        self.gru = nn.GRU(50, 48, batch_first=True, bidirectional=True)
        self.out = nn.Sequential(
            nn.Linear(96, 48), nn.SiLU(), nn.Dropout(0.1), nn.Linear(48, 4)
        )
        self.none = nn.Sequential(nn.Linear(192, 32), nn.SiLU(), nn.Linear(32, 1))

    def forward(self, x, end=None):
        # Avoid any access to frames after the actual end, including differences.
        if end is None:
            end = self.grid[-1].expand(len(x))
        visible = self.grid[None, :] <= end[:, None]
        x = torch.where(visible[:, :, None, None], x, 0.0)

        c, r, s, b, ref = x[..., :15].chunk(5, -1)
        u = (c - s, c - r, 150 * torch.log1p(((c - s) / (ref + 26)).clamp_min(-0.94)))[
            self.view
        ]
        init = u[:, :4].mean(1, keepdim=True)
        p = (u * init).sum(-1, keepdim=True) / (
            init.square().sum(-1, keepdim=True) + 20
        )
        a = torch.cat(
            [
                u / 12,
                (c - b) / 6,
                (r - s) / 9,
                init.expand_as(c) / 12,
                p,
                (u - p * init) / 6,
                (u - u[:, :, :5].mean(2, keepdim=True)) / 5,
                (u - torch.cat([u[:, :3], u[:, :-3]], 1)) / 6,
                x[..., 15:16],
                ((ref + c - 245) / 8).clamp(0, 1),
                ((ref - 245) / 8).clamp(0, 1),
                x[..., 18:20] / 14,
                visible[:, :, None, None].expand(-1, -1, 13, -1).float(),
            ],
            -1,
        )
        h = self.embed(a.clamp(-6, 6))
        if self.spatial:
            # Filtro temporal por zona con retardos de 0,5 y 1,5 segundos.
            def lag(k):
                return torch.cat([h[:, :1].expand(-1, k, -1, -1), h[:, :-k]], 1)

            h = h + self.update(
                torch.cat([h, h - lag(2), h - lag(6), h - self.graph @ h], -1)
            )
        local = self.local(h)
        pooled = (h * local[..., 1:].softmax(2)).sum(2)
        z = torch.cat(
            [
                pooled,
                h.mean(2),
                p.mean(2),
                self.grid[None, :, None].expand(len(x), -1, -1) / 10,
            ],
            -1,
        )
        y = self.gru(z)[0]
        score, residual, passed, remaining = self.out(y).unbind(-1)
        masked = y * visible[:, :, None]
        avg = masked.sum(1) / visible.sum(1, keepdim=True).clamp_min(1)
        last = masked.gather(
            1, (visible.sum(1) - 1).clamp_min(0)[:, None, None].expand(-1, 1, 96)
        )[:, 0]
        none = self.none(torch.cat([avg, last], 1))
        score = score.masked_fill(~visible, -60.0)
        logp = torch.cat(
            [score.log_softmax(1) + F.logsigmoid(-none), F.logsigmoid(none)], 1
        )
        return logp, residual, passed, local[..., 0], remaining


def loss(net, x, label, truth, shift=None):
    valid, event, t, _, _ = label.unbind(1)
    end = net.grid[-1].expand(len(x))
    if net.training:
        k = torch.randint(14, 76, (len(x) // 6,), device=x.device).clamp(max=37)
        end = net.grid[k].repeat_interleave(6)
        if net.spatial == 2:
            x = camera(x, net.grid)
    mask = (net.grid[None, :] <= end[:, None]).float()
    yes = event * (t <= end)
    logp, res, passed, local, rem = net(x, end)
    dt = net.grid - t[:, None]
    target = (-0.5 * (dt / 0.19).square()).masked_fill(mask == 0, -1e5).softmax(
        1
    ) * yes[:, None]
    cdf = target.cumsum(1)
    nll = -(target * logp[:, :-1]).sum(1) - (1 - yes) * logp[:, -1]

    def seen(a):
        return (a * mask).sum(1) / mask.sum(1)

    spatial = (local * 0.28 - truth[..., :13]).abs() / (0.1 + truth[..., :13].abs())
    residual = (res * 0.25 - truth[..., 13]).abs() / (0.09 + truth[..., 13].abs())
    # Un tiempo latente adjunto a una detención no es un tiempo observado.
    # Se sabe solo que falta al menos el tramo hasta el fin de observación.
    observed = F.smooth_l1_loss(rem * 2, (-dt).clamp(-3, 6), reduction="none", beta=0.5)
    lower = (end[:, None] - net.grid).clamp(0, 6)
    censored = (lower - rem * 2).relu()
    remaining = yes * seen(observed) + (1 - yes) * seen(censored) * 0.35
    time_loss = (logp[:, :-1].exp().cumsum(1) - cdf).square().mean(1)
    loss = (
        nll
        + 2 * time_loss
        + 0.36 * seen(spatial.mean(2))
        + 0.48 * seen(residual)
        + 0.42 * seen(F.binary_cross_entropy_with_logits(passed, cdf, reduction="none"))
        + (0.42 if net.kind == 2 else 0.18) * remaining
        + 0.6 * yes * (1 - (logp[:, :-1].exp() * (dt.abs() < 0.5)).sum(1))
    )
    weight = valid * (1 + 0.35 * (1 - yes))
    if net.kind == 1:
        weight = weight * (1 + 1.25 * yes * (t >= 6) + 0.65 * (1 - yes))
    return (loss * weight).sum() / weight.sum().clamp_min(1)
