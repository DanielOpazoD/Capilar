"""Graph on actual RGB patches. Each time logit has a bounded two-sample lookahead."""

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


def grid():
    a = np.arange(8) * np.pi / 4
    ring = np.stack([np.cos(a), np.sin(a)], 1)
    base = np.vstack([np.zeros((1, 2)), 0.78 * ring[::2], 1.49 * ring])
    # Farther-point insertion fills the same disk, preserving the original 13.
    v = np.linspace(-1.49, 1.49, 63)
    xy = np.stack(np.meshgrid(v, v), -1).reshape(-1, 2)
    xy = xy[np.sum(xy**2, axis=1) <= 1.49**2]
    distance = np.sum((xy[:, None] - base[None]) ** 2, -1).min(1)
    ext = []
    for i in range(114):
        z = xy[distance.argmax()]
        ext.append(z)
        distance = np.minimum(distance, np.sum((xy - z) ** 2, 1))
    return np.vstack([base, ext]).astype("f")


GRID = grid()


def layout(i):
    j = i % 9
    return ((13, 37, 61, 127)[j % 4] if j < 8 else 61, j >= 4, j != 8)


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.k, self.paired, self.graph = layout(index)
        self.view = index // 9
        self.register_buffer("grid", 0.5 + torch.arange(38) * 0.25)
        xy = torch.tensor(GRID[: self.k])
        d = torch.cdist(xy[:13], xy).square()
        # Compare each of 13 landmarks with a smooth neighborhood of sampled patches.
        self.register_buffer("pool", (-d / 0.26).softmax(-1))
        self.register_buffer(
            "adj", (-d[:, :13] / 0.58 - 100 * torch.eye(13)).softmax(-1)
        )
        self.register_buffer("rad", xy.norm(dim=-1)[None, None, :, None] / 1.49)
        self.stem = nn.Sequential(nn.Linear(21, 24), nn.SiLU(), nn.Linear(24, 16))
        self.fusion = nn.Sequential(
            nn.Linear(64, 24), nn.LayerNorm(24), nn.SiLU(), nn.Linear(24, 16)
        )
        self.vote = nn.Linear(16, 1)
        self.temporal = nn.GRU(34, 48, batch_first=True)
        self.local = nn.Sequential(nn.Linear(96, 40), nn.SiLU(), nn.Linear(40, 1))
        self.gate = nn.Sequential(nn.Linear(96, 40), nn.SiLU(), nn.Linear(40, 1))
        self.reached = nn.Linear(48, 1)

    def forward(self, x, end=None):
        if end is None:
            end = self.grid[-1].expand(len(x))
        valid = self.grid[None, :] <= end[:, None]
        # Discard unobserved values before camera contrasts.
        base = x[:, :1, :, :3]
        y = torch.where(valid[:, :, None, None], x[:, 1:, :, :3], base)
        diff = y - base
        c = diff[:, :, : self.k]
        ref = base[:, :, : self.k]
        shaft = diff[:, :, 135:].mean(2, keepdim=True)
        ring = diff[:, :, 127:135].mean(2, keepdim=True)
        u = c - shaft
        if self.view:
            u = 180 * torch.log(
                ((y[:, :, : self.k] + 14) / (ref + shaft + 14).clamp_min(1)).clamp_min(
                    0.05
                )
            )
        initial = u[:, :4].mean(1, keepdim=True)
        p = (u * initial).sum(-1, keepdim=True) / (
            initial.square().sum(-1, keepdim=True) + 20
        )

        def lag(a, k):
            return torch.cat([a[:, :1].expand(-1, k, -1, -1), a[:, :-k]], 1)

        q = torch.where(valid[:, :, None, None], x[:, 1:, : self.k, 3:], 0.0)
        f = torch.cat(
            [
                u / 12,
                (c - ring) / 12,
                initial.expand_as(c) / 14,
                p,
                (u - p * initial) / 6,
                (u - lag(u, 3)) / 6,
                ((ref + c - 242) / 12).clamp(0, 1),
                q,
                self.rad.expand_as(q),
            ],
            -1,
        )
        h = self.stem(f.clamp(-6, 6))
        local = self.pool @ h
        # Graph-free comparator uses the same 61 sites with fixed local pooling.
        neighbors = local - self.adj @ local if self.graph else torch.zeros_like(local)
        z = local + self.fusion(
            torch.cat(
                [local, neighbors, local - lag(local, 2), local - lag(local, 6)], -1
            )
        )
        pooled = (self.vote(z).softmax(2) * z).sum(2)
        inputs = torch.cat(
            [
                pooled,
                z.mean(2),
                p.mean(2),
                self.grid[None, :, None].expand(len(x), -1, 1) / 10,
            ],
            -1,
        )
        state = self.temporal(inputs)[0]
        last = (valid.sum(1) - 1).clamp_min(0)

        def read(idx):
            return state.gather(1, idx[..., None].expand(-1, -1, 48))

        ahead = read(
            torch.minimum(last[:, None], torch.arange(38, device=x.device)[None] + 2)
        )
        logits = (
            self.local(torch.cat([state, ahead], 2))
            .squeeze(-1)
            .masked_fill(~valid, -60.0)
        )
        avg = (state * valid[:, :, None]).sum(1) / valid.sum(1, keepdim=True).clamp_min(
            1
        )
        logit = self.gate(torch.cat([avg, read(last[:, None])[:, 0]], 1)).squeeze(-1)
        return logits, logit, self.reached(state).squeeze(-1)


def draw(data, batch):
    x, y = data
    n = batch // 6
    idx = (
        6 * torch.randint(len(x) // 6, (n, 1), device=x.device)
        + torch.arange(6, device=x.device)
    ).flatten()
    a = x[idx]

    def noise(k):
        return torch.randn(n, 1, 1, k, device=x.device).repeat_interleave(6, 0)

    # Shared camera and lighting within sextets. No duration or class provided.
    rgb = a[..., :3]
    gain = (1 + 0.09 * noise(1) + 0.045 * noise(3)).clamp(0.75, 1.4)
    gamma = (1 + 0.07 * noise(1)).clamp(0.8, 1.2)
    t = torch.arange(39, device=x.device)[None, :, None, None] / 38
    auto = (0.015 * noise(1) + 0.007 * noise(3)) * torch.sin(4 * t)
    color = 255 * gain * (rgb.clamp_min(0.1) / 255).pow(gamma) * (1 + auto)
    pulse = torch.exp(-((t - 0.58 - 0.20 * noise(1)) / 0.15).square())
    color[:, :, :127] += pulse * (noise(3) * 0.85)
    a[..., :3] = color.clamp(0, 255)
    return a, y[idx]


def loss(m, x, label):
    valid, event, t = label.unbind(1)
    end = m.grid[-1].expand(len(x))
    if m.training:
        end = m.grid[
            torch.randint(12, 78, (len(x) // 6,), device=x.device).clamp(max=37)
        ].repeat_interleave(6)
    visible = m.grid[None] <= end[:, None]
    yes = event * (t <= end)
    delta = m.grid[None] - t[:, None]
    target = (-0.5 * (delta / 0.24).square()).masked_fill(~visible, -1.0e5).softmax(1)
    logits, logit, passed = m(x, end)
    logp = logits.log_softmax(1)
    cdf = logp.exp().cumsum(1)
    c = F.binary_cross_entropy_with_logits(logit, yes, reduction="none")
    clock = -(target * logp).sum(1) + 2 * (cdf - target.cumsum(1)).square().mean(1)
    phase = F.binary_cross_entropy_with_logits(
        passed, yes[:, None] * target.cumsum(1), reduction="none"
    )
    phase = (phase * visible).sum(1) / visible.sum(1)
    inside = (logp.exp() * (delta.abs() < 0.5)).sum(1)
    per = 1.4 * c + yes * (clock + 0.6 * (1 - inside)) + 0.4 * phase
    result = (per * valid).sum() / valid.sum().clamp_min(1)
    if m.paired:
        # Same optical sequence before the simulated crossing. A matched positive
        # can have rebound or weaker amplitude. Never pair different subjects.
        def parts(a):
            b = a.reshape(len(x) // 6, 6, -1)
            return b[:, (0, 2)], b[:, (4, 5)], b[:, (1, 3)]

        a, b, neg = parts(logit)
        u, v, _ = parts(cdf)
        va, vb, vn = parts(valid)
        ya, yb, _ = parts(yes)
        mask = va * vb * ya * yb
        consistency = (a.sigmoid() - b.sigmoid()).square() + 4 * (u - v).square().mean(
            -1, keepdim=True
        )
        sep = F.softplus(0.6 + neg - a) * va * vn * ya
        result = result + 0.84 * (mask * consistency).mean() + 0.40 * sep.mean()
    return result
