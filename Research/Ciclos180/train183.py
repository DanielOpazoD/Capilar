"""Cuatro brazos por semilla. Misma arquitectura, 66 o 192 entradas, muestreo uniforme o activo."""

import time
import torch
from torch import nn
import torch.nn.functional as F
import numpy as np


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 2
        self.dense = bool(self.family & 1)
        self.active = self.family >= 2
        self.register_buffer("axis", torch.arange(38) * 0.25 + 0.5)
        self.register_buffer(
            "scale", torch.tensor([1, 1, 1, 1, 6, 6, 6, 8, 12, 15, 15, 7, 8.0])
        )
        self.nodes = nn.Sequential(
            nn.Linear(19, 40), nn.SiLU(), nn.Linear(40, 24), nn.SiLU()
        )
        self.embed = nn.Sequential(
            nn.Linear(24 * 4 + 23 + 1, 96), nn.SiLU(), nn.Dropout(0.08)
        )
        self.past = nn.GRU(
            96, 72, 2, batch_first=True, bidirectional=True, dropout=0.12
        )
        self.norm = nn.LayerNorm(144)
        self.date = nn.Sequential(nn.Linear(144, 64), nn.SiLU(), nn.Linear(64, 1))
        self.cross = nn.Sequential(nn.Linear(288, 64), nn.SiLU(), nn.Linear(64, 1))

    def forward(self, x):
        v = x[:, :, :169].unflatten(2, (13, 13)) * self.scale
        a = x[:, :, 169:]
        if not self.dense:
            v = torch.cat([v[..., :4], torch.zeros_like(v[..., 4:])], -1)
            a = torch.cat([a[:, :, :14], torch.zeros_like(a[:, :, 14:])], -1)
        rgb = v[..., :3]
        diff = torch.diff(rgb, dim=1, prepend=rgb[:, :1])
        common = 0.5 * (a[:, :, :3] + a[:, :, 7:10])
        z = self.nodes(torch.cat([v, rgb - common[:, :, None], diff], -1).clamp(-8, 8))
        h = torch.cat(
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
        f = self.norm(self.past(self.embed(h))[0])
        timing = self.date(f).squeeze(-1).log_softmax(-1)
        gate = self.cross(torch.cat([f.mean(1), f[:, -1]], 1))
        return torch.cat([timing + gate, torch.zeros_like(gate)], 1)


def loss(m, x, y):
    logits = m(x)
    truth = (y[:, 0:1] > 0) & (m.axis >= y[:, 1:2])
    index = 38 - truth.sum(1)
    prob = logits.softmax(1)
    dist = prob[:, :38].cumsum(1)
    score = (dist - truth.float()).square()
    return F.cross_entropy(logits, index) + 5 * score.mean() + 2 * score[:, -1].mean()


def draw(x, y, batch, m, data):
    # Consultar el posterior sobre un conjunto de perfiles. Un cuarto del lote
    # proviene de casos inciertos con iluminación perturbada y el resto es aleatorio.
    n = batch // 4
    i = torch.randint(len(x), (batch,), device=x.device)
    candidates = torch.randint(len(x), (n * 4,), device=x.device)
    noise = torch.randn(n * 4, 1, 3, device=x.device)
    slope = (
        (m.axis[None, :, None] - torch.rand(n * 4, 1, 1, device=x.device) * 6) / 3
    ).clamp(0, 1)
    change = 0.085 * noise * slope
    v = x[candidates].clone()
    cells = v[:, :, :169].unflatten(2, (13, 13))
    strength = torch.rand(n * 4, 1, 1, 1, device=x.device)
    cells[..., :3] += change[:, :, None] * (0.65 + strength * 0.7)
    v[:, :, 169:172] += change
    v[:, :, 176:179] += change
    if m.active:
        m.eval()
        with torch.no_grad():
            post = m(v).softmax(-1)
            p = post[:, -1]
            uncertainty = p * (1 - p) + 0.05 * (1 - post.square().sum(-1))
            pick = uncertainty.reshape(n, 4).argmax(1) + 4 * torch.arange(
                n, device=x.device
            )
        m.train()
    else:
        pick = 4 * torch.arange(n, device=x.device)
    return torch.cat([x[i[n:]], v[pick]]), torch.cat([y[i[n:]], y[candidates[pick]]])


def train(index, data, device, steps=2700, batch=96, limit=145.0):
    start = time.monotonic()
    torch.manual_seed(1830073 + index % 2)
    x, y = data["entrena"]
    model = Net(index).to(device)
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
        score = loss(model, *draw(x, y, batch, model, data))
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
