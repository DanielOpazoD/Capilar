"""Ensayo factorial. Anchura temporal y pérdida de sesgo, con cabeza de suficiencia separada."""

import time
import torch
from torch import nn
import torch.nn.functional as F
import numpy as np


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 2
        self.register_buffer("axis", torch.arange(38) * 0.25 + 0.5)
        self.nodes = nn.Sequential(
            nn.Linear(12, 36), nn.SiLU(), nn.Linear(36, 24), nn.SiLU()
        )
        self.embed = nn.Sequential(
            nn.Linear(4 * 24 + 15, 96), nn.SiLU(), nn.Dropout(0.08)
        )
        self.past = nn.GRU(
            96, 72, 2, batch_first=True, bidirectional=True, dropout=0.12
        )
        self.norm = nn.LayerNorm(144)
        self.date = nn.Sequential(nn.Linear(144, 64), nn.SiLU(), nn.Linear(64, 1))
        self.cross = nn.Sequential(nn.Linear(288, 64), nn.SiLU(), nn.Linear(64, 1))
        self.trust = nn.Sequential(nn.Linear(288 + 5, 64), nn.SiLU(), nn.Linear(64, 2))

    def forward(self, x, aux=False):
        a = x[:, :, :14]
        v = x[:, :, 14:66].unflatten(2, (13, 4))
        rgb = v[..., :3]
        common = 0.5 * (a[:, :, :3] + a[:, :, 7:10])
        rel = rgb - common[:, :, None, :]
        diff = torch.diff(rgb, dim=1, prepend=rgb[:, :1])
        contrast = rel[..., 1:2] - rel[..., 0:1]
        spatial = contrast - contrast.mean(2, keepdim=True)
        z = self.nodes(torch.cat([v, rel, diff, contrast, spatial], -1).clamp(-8, 8))
        context = torch.cat(
            [
                z[:, :, 0],
                z[:, :, 1:5].mean(2),
                z[:, :, 5:].mean(2),
                z.amax(2),
                a,
                self.axis[None, :, None].expand(len(x), -1, -1) / 10,
            ],
            2,
        )
        h = self.norm(self.past(self.embed(context))[0])
        features = torch.cat([h.mean(1), h[:, -1]], 1)
        gate = self.cross(features)
        timing = self.date(h).squeeze(-1).log_softmax(-1)
        logits = torch.cat([timing + gate, torch.zeros_like(gate)], 1)
        if not aux:
            return logits
        p = timing.exp()
        mean = (p * (self.axis - 0.125)).sum(1)
        var = (p * (self.axis - 0.125 - mean[:, None]).square()).sum(1)
        mass = p.unfold(1, 4, 1).sum(2).amax(1)
        entropy = -(p * timing).sum(1)
        stats = torch.stack([mean / 10, var.sqrt(), mass, entropy, gate[:, 0]], 1)
        return logits, self.trust(torch.cat([features, stats], 1).detach()), mean, var


def proper(m, logits, y):
    truth = (y[:, 0:1] > 0) & (m.axis >= y[:, 1:2])
    index = 38 - truth.sum(1)
    score = (logits.softmax(1)[:, :38].cumsum(1) - truth.float()).square()
    return F.cross_entropy(logits, index) + 5 * score.mean() + 2 * score[:, -1].mean()


def loss(m, x, y):
    return proper(m, m(x), y)


def objective(m, x, y):
    logits, trust, mean, var = m(x, aux=True)
    value = proper(m, logits, y)
    # La cabeza de suficiencia anticipa dos riesgos para una toma aislada.
    # Por diseño no modifica el extractor ni recibe el tiempo real como entrada.
    err = mean - y[:, 1]
    valid = y[:, 0] > 0
    outcomes = torch.stack([valid & (err.abs() < 0.5), valid & (err.abs() < 1)], 1)
    value = value + 0.65 * F.binary_cross_entropy_with_logits(trust, outcomes.float())
    if m.family >= 2:
        # Residuo medio por intervalos solapados. Se modera en curvas ambiguas.
        centers = torch.arange(1.0, 10.0, device=x.device)
        w = (1 - (y[:, 1:2] - centers).abs()).relu() * valid[:, None]
        w = w / (1 + var.detach()[:, None])
        support = w.sum(0)
        moment = (w * err[:, None].clamp(-1.5, 1.5)).sum(0) / (support + 0.75)
        value = value + 1.8 * moment.square().mean()
    return value


def train(index, data, device, steps=3200, batch=96, limit=200.0):
    start = time.monotonic()
    torch.manual_seed(1950073 + index % 2)
    x, y = data["entrena"]
    model = Net(index).to(device)
    old = torch.nonzero(y[:, 3] == 0).flatten()
    hist = torch.nonzero((y[:, 3] == 0) & (y[:, 2] >= 0)).flatten()
    new = torch.nonzero((y[:, 3] == 1 + model.family % 2) & (y[:, 2] >= 0)).flatten()
    for pool in [hist, new]:
        j = y[pool, 2].long()
        assert (
            len(pool) > 0
            and torch.all(y[j, 0] == 0)
            and torch.all(y[j, 3] == y[pool, 3])
        )

    def sample(pool, n):
        return pool[torch.randint(len(pool), (n,), device=device)]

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
