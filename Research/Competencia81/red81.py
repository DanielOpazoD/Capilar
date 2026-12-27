"""Two conditional forecasts per patch. All comparisons are booked at maturity."""

import torch
from torch import nn
from torch.nn import functional as F

HORIZONS = (1, 3, 6)


def lag(x, k):
    return torch.cat([x[:, :1].expand(-1, k, *x.shape[2:]), x[:, :-k]], 1)


def optical(x):
    rgb = x[:, 1:, :, :3] - x[:, :1, :, :3]
    core = rgb[:, :, :13]
    ring = rgb[:, :, 13:14]
    shaft = rgb[:, :, 14:]
    # Green differential and red/green and blue/green contrasts, all in RGB space.
    d = core - 0.7 * shaft - 0.3 * ring
    r, g, b = d.unbind(-1)
    return torch.stack([g, g - r, g - b], -1), core - ring, core - shaft


def compare(signal, pred):
    """Return per-horizon robust errors [B,T,H,2]. First available forecast at bin 1."""
    losses = []
    for i, k in enumerate(HORIZONS):
        truth = signal[:, k:, :, :, None]
        error = (truth - pred[:, :-k, :, :, i, :]) / 2.5
        robust = (torch.sqrt(1 + error.square()) - 1).mean((2, 3))
        losses.append(F.pad(robust, (0, 0, k, 0)))
    return torch.stack(losses, 2)


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 3
        self.k = 13
        self.register_buffer("grid", 0.5 + torch.arange(38) * 0.25)
        self.register_buffer(
            "radius", torch.tensor([0] + [0.5] * 4 + [1.0] * 8).view(1, 1, 13, 1)
        )
        self.stem = nn.Sequential(
            nn.Linear(20, 36), nn.SiLU(), nn.Linear(36, 24), nn.LayerNorm(24)
        )
        self.weight = nn.Linear(24, 1)
        self.gru = nn.GRU(49, 64, batch_first=True)
        self.forecast = nn.Sequential(nn.Linear(88, 48), nn.SiLU(), nn.Linear(48, 18))
        self.judge = nn.GRU(73, 36, batch_first=True)
        self.time = nn.Sequential(nn.Linear(72, 36), nn.SiLU(), nn.Linear(36, 1))
        self.cross = nn.Linear(36, 1)
        self.gate = nn.Sequential(nn.Linear(72, 32), nn.SiLU(), nn.Linear(32, 1))

    def forward(self, x, end=None):
        if end is None:
            end = self.grid[-1].expand(len(x))
        mask = self.grid[None] <= end[:, None]
        u, a, b = optical(x)
        # No average over future frames, including at the start.
        quality = x[:, 1:, :13, 3:]
        parts = [
            u / 10,
            a / 10,
            b / 10,
            (u - lag(u, 1)) / 4,
            (u - lag(u, 4)) / 6,
            u[:, :1].expand_as(u) / 14,
            quality,
            self.radius.expand_as(quality),
        ]
        h = self.stem(torch.cat(parts, -1).clamp(-7, 7))
        pooled = (self.weight(h).softmax(2) * h).sum(2)
        state = self.gru(
            torch.cat(
                [
                    pooled,
                    h.mean(2),
                    self.grid[None, :, None].expand(len(x), -1, 1) / 10,
                ],
                2,
            )
        )[0]
        forecasts = self.forecast(
            torch.cat([h, state[:, :, None, :].expand(-1, -1, 13, -1)], -1)
        ).reshape(len(x), 38, 13, 3, 3, 2)
        forecasts = u[..., None, None] + 6 * forecasts
        errors = compare(u, forecasts)
        # Compare ONLY arrived frames. Detach prevents a classification gradient
        # from teaching the heads to fabricate a larger error on one side.
        delta = (errors[:, :, :, 1] - errors[:, :, :, 0]).detach().clamp(-1, 1)
        cumulative = delta.cumsum(1)
        competition = torch.cat(
            [10 * delta, 4 * cumulative, errors.detach().mean(-1)], -1
        )
        if self.family < 2:
            competition = torch.zeros_like(competition)
        z = self.judge(torch.cat([state, competition.clamp(-5, 5)], -1))[0]
        last = (mask.sum(1) - 1).clamp_min(0)

        def take(idx):
            return z.gather(1, idx[..., None].expand(-1, -1, 36))

        after = take(
            torch.minimum(last[:, None], torch.arange(38, device=x.device)[None] + 2)
        )
        logits = (
            self.time(torch.cat([z, after], 2)).squeeze(2).masked_fill(~mask, -80.0)
        )
        avg = (z * mask[..., None]).sum(1) / mask.sum(1, keepdim=True).clamp_min(1)
        gate = self.gate(torch.cat([avg, take(last[:, None])[:, 0]], 1)).squeeze(-1)
        return logits, gate, self.cross(z).squeeze(2), errors, forecasts


def draw(data, batch):
    x, y = data
    idx = (
        6 * torch.randint(len(x) // 6, (batch // 6, 1), device=x.device)
        + torch.arange(6, device=x.device)
    ).flatten()
    return x[idx], y[idx]


def augment(x, strong):
    def noise(k):
        return torch.randn(len(x) // 6, 1, 1, k, device=x.device).repeat_interleave(
            6, 0
        )

    gain = 1 + 0.08 * noise(1) + 0.035 * noise(3)
    scale = noise(1)
    phase = noise(1)
    t = torch.arange(39, device=x.device)[None, :, None, None] / 38
    exposure = 1 + (0.014 * noise(1) + 0.007 * noise(3)) * torch.sin(5 * t + phase)
    rgb = x[..., :3]
    if strong:
        delta = rgb[:, 1:, :13] - rgb[:, :1, :13]
        ref = rgb[:, 1:, 14:] - rgb[:, :1, 14:]
        # Amplify only the local, smoothed component; no label or true T90.
        local = (delta - ref).mean(2, keepdim=True)
        extra = (scale * 0.65 + 0.40).clamp(-0.3, 1.6) * local
        rgb = rgb.clone()
        rgb[:, 1:, :13] += extra
    return torch.cat([(gain * exposure * rgb).clamp(0, 255), x[..., 3:]], -1)


def loss(m, x, label):
    valid, event, t = label.unbind(1)
    if m.training:
        x = augment(x, m.family == 3)
    end = m.grid[-1].expand(len(x))
    if m.training:
        end = m.grid[
            torch.randint(11, 72, (len(x) // 6,), device=x.device).clamp(max=37)
        ].repeat_interleave(6)
    logits, gate, passed, err, _ = m(x, end)
    visible = m.grid[None] <= end[:, None]
    yes = event * (t <= end)
    gap = m.grid[None] - t[:, None]
    target = (-0.5 * (gap / 0.22).square()).masked_fill(~visible, -1e5).softmax(1)
    logp = logits.log_softmax(1)
    clock = -(target * logp).sum(1) + 2 * (
        logp.exp().cumsum(1) - target.cumsum(1)
    ).square().mean(1)
    close = (logp.exp() * (gap.abs() < 0.5)).sum(1)
    phase = F.binary_cross_entropy_with_logits(
        passed, yes[:, None] * target.cumsum(1), reduction="none"
    )
    base = (
        1.6 * F.binary_cross_entropy_with_logits(gate, yes, reduction="none")
        + yes * (clock + 0.65 * (1 - close))
        + 0.45 * (phase * visible).sum(1) / visible.sum(1)
    )
    # Only paired stops teach B. Nulls and still-active negatives train rejection.
    slot = torch.arange(len(x), device=x.device) % 6
    paired = (slot < 4) | (event > 0)
    own = err[:, :, :, 0] * event[:, None, None] + err[:, :, :, 1] * (
        1 - event[:, None, None]
    )
    pred = (own.mean(2) * visible).sum(1) / visible.sum(1)
    if m.family:
        base = base + 1.7 * pred * paired
    # Match positive and stopped examples from each same-hand sextet.
    g = gate.reshape(-1, 6)
    v = (valid * yes).reshape(-1, 6)[:, (0, 2)] * valid.reshape(-1, 6)[:, (1, 3)]
    rank = F.softplus(0.45 + g[:, (1, 3)] - g[:, (0, 2)])
    return (base * valid).sum() / valid.sum().clamp_min(1) + 0.45 * (rank * v).mean()
