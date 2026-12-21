"""Cuatro ramas acumulativas con dos semillas y la misma distribución de lotes."""

import time
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 2
        self.register_buffer("axis", torch.arange(38) * 0.25 + 0.5)
        theta = torch.arange(8) * np.pi / 4
        coords = torch.stack([theta.cos(), theta.sin()], 1)
        self.register_buffer(
            "coords", torch.cat([torch.zeros(1, 2), 0.78 * coords[::2], 1.49 * coords])
        )
        self.stop = nn.GRU(13 + 14, 48, batch_first=True)
        self.change = nn.Linear(48, 13)
        self.nodes = nn.Sequential(
            nn.Linear(17, 40), nn.SiLU(), nn.Linear(40, 24), nn.SiLU()
        )
        self.embed = nn.Sequential(
            nn.Linear(24 * 6 + 15, 96), nn.SiLU(), nn.Dropout(0.08)
        )
        self.past = nn.GRU(
            96, 72, 2, batch_first=True, bidirectional=True, dropout=0.12
        )
        self.norm = nn.LayerNorm(144)
        self.date = nn.Sequential(nn.Linear(144, 64), nn.SiLU(), nn.Linear(64, 1))
        self.cross = nn.Sequential(nn.Linear(288, 64), nn.SiLU(), nn.Linear(64, 1))

    def forecast(self, x):
        # El instante objetivo viene cuatro ventanas después del último dato del prefijo.
        a = x[:, :, :14]
        v = x[:, :, 14:66].unflatten(2, (13, 4))
        ref = 0.5 * (a[:, :, :3] + a[:, :, 7:10])
        c = v[:, :, :, 1] - v[:, :, :, 0] - (ref[:, :, 1] - ref[:, :, 0]).unsqueeze(-1)
        h = self.stop(torch.cat([c, a], 2))[0]
        return c, c + self.change(h)

    def forward(self, x, aux=False):
        v = x[:, :, 14:66].unflatten(2, (13, 4))
        a = x[:, :, :14]
        rgb = v[..., :3]
        ref = 0.5 * (a[:, :, :3] + a[:, :, 7:10])
        diff = torch.diff(rgb, dim=1, prepend=rgb[:, :1])
        c, p = self.forecast(x)
        # La pérdida de clasificación no entrena el pronosticador de controles.
        r = c[:, 4:] - p[:, :-4]
        innovation = F.pad(r.detach(), (0, 0, 4, 0)).unsqueeze(-1)
        if self.family < 2:
            innovation = torch.zeros_like(innovation)
        grad = x[:, :, 66:].unflatten(2, (13, 2))
        coords = self.coords.expand(len(x), x.shape[1], -1, -1)
        corona = c[:, :, 5:]
        lap = F.pad(corona - 0.5 * (corona.roll(1, 2) + corona.roll(-1, 2)), (5, 0))
        geom = torch.cat(
            [coords, grad * 20, lap.unsqueeze(-1) * 4, (c - c[:, :, :1]).unsqueeze(-1)],
            -1,
        )
        if self.family != 3:
            geom = torch.zeros_like(geom)
        z = self.nodes(
            torch.cat(
                [v, rgb - ref[:, :, None, :], diff, innovation * 4, geom], -1
            ).clamp(-8, 8)
        )
        moments = (z.transpose(-1, -2) @ self.coords / 8).flatten(2)
        if self.family != 3:
            moments = torch.zeros_like(moments)
        context = torch.cat(
            [
                z[:, :, 0],
                z[:, :, 1:5].mean(2),
                z[:, :, 5:].mean(2),
                z.amax(2),
                moments,
                a,
                self.axis[None, :, None].expand(len(x), -1, -1) / 10,
            ],
            2,
        )
        f = self.norm(self.past(self.embed(context))[0])
        timing = self.date(f).squeeze(-1).log_softmax(-1)
        gate = self.cross(torch.cat([f.mean(1), f[:, -1]], 1))
        logits = torch.cat([timing + gate, torch.zeros_like(gate)], 1)
        return (logits, gate[:, 0], r) if aux else logits


def proper(m, logits, y):
    truth = (y[:, 0:1] > 0) & (m.axis >= y[:, 1:2])
    index = 38 - truth.sum(1)
    prob = logits.softmax(1)
    score = (prob[:, :38].cumsum(1) - truth.float()).square()
    return F.cross_entropy(logits, index) + 5 * score.mean() + 2 * score[:, -1].mean()


def loss(m, x, y):
    return proper(m, m(x), y)


def objective(m, x, y, ids):
    n = len(ids) // 4
    logits, g, r = m(x[ids], aux=True)
    target = y[ids]
    objective = proper(m, logits, target)
    if m.family >= 1:
        objective = objective + 0.48 * F.softplus(0.5 - g[:n] + g[n : 2 * n]).mean()
    if m.family >= 2:
        # Solo detenciones observadas y sus prefijos. El pronóstico a un segundo
        # se evalúa sobre el segmento tardío de los controles emparejados.
        objective = objective + 2 * F.smooth_l1_loss(
            r[n : 2 * n, 12:], torch.zeros_like(r[n : 2 * n, 12:]), beta=0.07
        )
    return objective


def train(index, data, device, steps=3000, batch=96, limit=190.0):
    start = time.monotonic()
    torch.manual_seed(1890073 + index % 2)
    x, y = data["entrena"]
    pair = torch.nonzero(y[:, 2] >= 0).flatten()
    assert len(pair) > 0 and torch.all(y[y[pair, 2].long(), 0] == 0)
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
        chosen = pair[torch.randint(len(pair), (batch // 4,), device=device)]
        ids = torch.cat(
            [
                chosen,
                y[chosen, 2].long(),
                torch.randint(len(x), (batch // 2,), device=device),
            ]
        )
        score = objective(model, x, y, ids)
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
