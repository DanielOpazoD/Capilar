"""Dos estimadores sin parámetros comunes y entrenamiento por pares."""

import torch
from torch import nn
from torch.nn import functional as F


def lag(x, k):
    return torch.cat([x[:, :1].expand(-1, k, -1, -1), x[:, :-k]], 1)


def signal(x):
    # No normalizar contra la cola. Reposo, anillo y falange son observaciones.
    raw = x[:, 1:, :, :3] - x[:, :1, :, :3]
    core, ring, shaft = raw[:, :, :13], raw[:, :, 13:14], raw[:, :, 14:]
    a = core - shaft
    b = core - ring
    d = 0.7 * a + 0.3 * b
    r, g, blue = d.unbind(-1)
    v = torch.stack([g, g - r, g - blue], -1)
    chrom = torch.log(x[..., :3].clamp_min(1) + 8)
    chrom = chrom[:, 1:] - chrom[:, :1]
    chrom = chrom[:, :, :13] - chrom[:, :, 14:]
    c = chrom[..., 1:2] - chrom[..., :1]
    return torch.cat(
        [
            a / 10,
            b / 10,
            v / 8,
            (v - lag(v, 1)) / 4,
            (v - lag(v, 4)) / 6,
            v[:, :1].expand_as(v) / 14,
            c * 12,
            x[:, 1:, :13, 3:],
        ],
        -1,
    ).clamp(-7, 7)


class Encoder(nn.Module):
    def __init__(self, bidirectional=True):
        super().__init__()
        self.stem = nn.Sequential(
            nn.Linear(21, 36), nn.SiLU(), nn.Linear(36, 24), nn.LayerNorm(24)
        )
        self.attention = nn.Linear(24, 1)
        self.rnn = nn.GRU(49, 48, batch_first=True, bidirectional=bidirectional)

    def forward(self, f, grid, mask):
        h = self.stem(f)
        regional = (self.attention(h).softmax(2) * h).sum(2)
        u = torch.cat(
            [regional, h.mean(2), grid[None, :, None].expand(len(f), -1, 1) / 10], -1
        )
        # La red bidireccional solo recibe el prefijo disponible, con cola nula.
        return self.rnn(u.masked_fill(~mask[..., None], 0))[0]


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        self.invariant = self.family % 2 == 1
        self.specialist = self.family >= 2
        self.k = 13
        self.register_buffer("grid", 0.5 + torch.arange(38) * 0.25)
        self.register_buffer(
            "radius", torch.tensor([0] + [0.5] * 4 + [1.0] * 8).view(1, 1, 13, 1)
        )
        self.guard = Encoder()
        self.timer = Encoder(False)
        self.classify = nn.Sequential(nn.Linear(192, 48), nn.SiLU(), nn.Linear(48, 1))
        self.progress = nn.Linear(96, 1)
        self.date = nn.Sequential(nn.Linear(96, 48), nn.SiLU(), nn.Linear(48, 1))

    def forward(self, x, end=None):
        if end is None:
            end = self.grid[-1].expand(len(x))
        mask = self.grid[None] <= end[:, None]
        f = torch.cat([signal(x), self.radius.expand(len(x), 38, -1, -1)], -1)
        z = self.guard(f, self.grid, mask)
        mean = (z * mask[..., None]).sum(1) / mask.sum(1, keepdim=True).clamp_min(1)
        peak = z.masked_fill(~mask[..., None], -1e4).amax(1)
        gate = self.classify(torch.cat([mean, peak], 1)).squeeze(-1)
        u = self.timer(f, self.grid, mask)
        # Cada puntuación local puede consultar solo dos ventanas posteriores.
        # La normalización global y la admisión siguen siendo retrospectivas.
        last = (mask.sum(1) - 1).clamp_min(0)
        ix = torch.minimum(torch.arange(38, device=x.device)[None] + 2, last[:, None])
        after = u.gather(1, ix[..., None].expand(-1, -1, 48))
        logits = (
            self.date(torch.cat([u, after], -1)).squeeze(-1).masked_fill(~mask, -80.0)
        )
        return logits, gate, self.progress(z).squeeze(-1)


def draw(data, batch):
    x, y = data
    # Una quinta parte aproximada de manos nuevas por lote. No subir sus semillas.
    a = torch.randint(0, 720, (batch // 10, 1), device=x.device)
    b = torch.randint(720, 760, a.shape, device=x.device)
    idx = torch.where(torch.rand(a.shape, device=x.device) < 0.2, b, a)
    i = (10 * idx + torch.arange(10, device=x.device)).flatten()
    return x[i], y[i]


def augment(x):
    def noise(k):
        return torch.randn(len(x) // 10, 1, 1, k, device=x.device).repeat_interleave(
            10, 0
        )

    t = torch.arange(39, device=x.device)[None, :, None, None] / 38
    rgb = x[..., :3]
    delta = rgb[:, 1:, :13] - rgb[:, :1, :13]
    ref = rgb[:, 1:, 14:] - rgb[:, :1, 14:]
    extra = (noise(1) * 0.45 + 0.23).clamp(-0.24, 1.25) * (delta - ref).mean(
        2, keepdim=True
    )
    rgb = rgb.clone()
    rgb[:, 1:, :13] += extra
    rgb = (
        rgb
        * (1 + 0.07 * noise(1) + 0.03 * noise(3))
        * (1 + 0.014 * noise(1) * torch.sin(t * 5 + noise(1)))
    )
    return torch.cat([rgb.clamp(0, 255), x[..., 3:]], -1)


def loss(m, x, label):
    valid, event, t = label.unbind(1)
    end = m.grid[-1].expand(len(x))
    if m.training:
        x = augment(x)
        end = m.grid[
            torch.randint(16, 92, (len(x) // 10,), device=x.device).clamp(max=37)
        ].repeat_interleave(10)
    logits, gate, phase = m(x, end)
    visible = m.grid[None] <= end[:, None]
    yes = event * (t <= end)
    gap = m.grid[None] - t[:, None]
    target = (-0.5 * (gap / 0.21).square()).masked_fill(~visible, -1e5).softmax(1)
    logp = logits.log_softmax(1)
    p = logp.exp()
    cdf = p.cumsum(1)
    truth = target.cumsum(1)
    clock = -(target * logp).sum(1) + 4 * (cdf - truth).square().mean(1)
    near = (p * (gap.abs() < 0.5)).sum(1)
    # El experto ve todas las clases al decidir, pero aprende el tiempo sobre todo en largos.
    weight = (0.18 + 1.60 * (t >= 4)) if m.specialist else 1.0
    phase_loss = F.binary_cross_entropy_with_logits(
        phase, truth * yes[:, None], reduction="none"
    )
    gate_loss = F.binary_cross_entropy_with_logits(gate, yes, reduction="none")
    per = 1.65 * gate_loss + 0.42 * (phase_loss * visible).sum(1) / visible.sum(1)
    per = per + yes * weight * (clock + 0.75 * (1 - near))
    g = gate.view(-1, 10)
    ok = (valid * yes).view(-1, 10)
    valid = valid.view(-1, 10)
    a, b = [0, 2, 2, 2], [1, 3, 8, 9]
    rank = F.softplus(0.45 + g[:, b] - g[:, a]) * ok[:, a] * valid[:, b]
    total = (per.view(-1, 10) * valid).sum() / valid.sum().clamp_min(
        1
    ) + 0.6 * rank.mean()
    if m.invariant:
        a, b = [0, 2], [6, 7]
        both = ok[:, a] * ok[:, b]
        # La diferencia entre distribuciones se mide en segundos.
        c = cdf.view(-1, 10, 38)
        dist = 0.25 * (c[:, a] - c[:, b]).abs().sum(-1)
        odds = F.smooth_l1_loss(g[:, a], g[:, b], reduction="none")
        total = total + (
            (0.78 * dist + 0.32 * odds) * both
        ).sum() / both.sum().clamp_min(1)
    return total
