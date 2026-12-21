"""T90 en 38 intervalos y sin cruce. Cada prefijo de descriptores tiene su propia distribución."""

import time
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F


class Net(nn.Module):
    def __init__(self, index):
        super().__init__()
        self.family = index // 2
        self.embed = nn.Sequential(nn.Linear(10, 32), nn.SiLU(), nn.Linear(32, 16))
        self.compress = nn.Sequential(
            nn.Linear(16 * 3 + 14 + 3, 96), nn.SiLU(), nn.Linear(96, 80)
        )
        self.history = nn.GRU(80, 96, 2, batch_first=True, dropout=0.10)
        self.norm = nn.LayerNorm(96)
        self.local = nn.Linear(96, 34)
        self.query = nn.Linear(96, 32)
        self.future = nn.Linear(96, 39)
        self.aux = nn.Linear(96, 3)
        axis = torch.arange(38).float() / 4 + 0.5
        self.register_buffer("axis", axis)
        self.register_buffer("past", axis[:, None] >= axis[None, :])
        self.register_buffer(
            "time", torch.stack([axis / 10, axis.log(), axis.sqrt()], -1)
        )

    def forward(self, x):
        refs = x[:, :, 178:192]
        cells = x[:, :, 192:].unflatten(-1, (13, 4))
        v = cells[..., :3]
        light = (refs[:, :, :3] + refs[:, :, 7:10]) * 0.5
        if self.family & 1:
            v = v - light.unsqueeze(2)
            refs = torch.cat(
                [
                    refs[:, :, :3] - light,
                    refs[:, :, 3:7],
                    refs[:, :, 7:10] - light,
                    refs[:, :, 10:],
                ],
                -1,
            )
        delta = torch.diff(v, dim=1, prepend=v[:, :1])
        relative = v - v.mean(2, keepdim=True)
        z = self.embed(torch.cat([v, delta, relative, cells[..., 3:]], -1))
        p = torch.cat(
            [
                z[:, :, 0],
                z[:, :, 1:5].mean(2),
                z[:, :, 5:].mean(2),
                refs,
                self.time.expand(len(x), -1, -1),
            ],
            2,
        )
        h = self.norm(self.history(self.compress(p))[0])
        key = self.local(h)
        # Un intervalo ya observado tiene su propia memoria. Las consultas
        # anteriores jamás acceden a claves de intervalos futuros.
        seen = self.query(h) @ key[:, :, :32].transpose(1, 2) / 5.657 + key[
            :, :, 32
        ].unsqueeze(1)
        logits = self.future(h)
        times = torch.where(self.past, seen, logits[:, :, :38])
        return (
            torch.cat([times, logits[:, :, 38:]], 2),
            self.aux(h),
            key[:, :, 33].sigmoid(),
        )


def loss(m, x, y):
    logits, aux, off = m(x)
    target = y[:, 6:44]
    crossed = (m.axis >= y[:, 1:2]).float() * y[:, :1]
    k = 38 - crossed.sum(1).long()
    p = logits.softmax(2)
    nll = (
        -logits.log_softmax(2).gather(2, k[:, None, None].expand(-1, 38, 1)).squeeze(-1)
    )
    cum = p[:, :, :38].cumsum(2)
    brier = (cum - crossed[:, None, :]).square()
    present = cum.diagonal(dim1=1, dim2=2)
    focus = 1 + 2 * torch.exp(-20 * (target - 0.1).abs())
    deficit = (focus * (aux[:, :, 0] - target).abs()).mean()
    color = F.smooth_l1_loss(
        aux[:, :, 1:], y[:, 44:].reshape(len(y), 38, 13, 3).mean(2)[:, :, 1:], beta=0.08
    )
    offset = off.gather(1, k.clamp_max(37)[:, None])
    u = ((m.axis[k.clamp_max(37)][:, None] - y[:, 1:2]) * 4).clamp(0, 1)
    timing = ((offset - u).square() * y[:, :1]).mean()
    return (
        nll.mean()
        + 0.7 * nll[:, -1].mean()
        + 6 * brier.mean()
        + 3 * ((present - crossed).square() * focus).mean()
        + 7 * deficit
        + 1.5 * color
        + 0.5 * timing
    )


def draw(x, y, batch, m, data):
    i = torch.randint(len(x), (batch,), device=x.device)
    z = x[i].clone()
    slope = (m.axis / 10)[None, :, None]
    noise = torch.randn(batch, 1, 3, device=x.device) * 0.16 * slope
    cells = z[:, :, 192:].unflatten(-1, (13, 4))
    cells[..., :3] += noise[:, :, None]
    for j in (178, 185):
        z[:, :, j : j + 3] += noise
    if m.family >= 2:
        j = torch.randint(len(data["directo"]), (batch,), device=x.device)
        z[:, :, 178:] += (
            (data["comprimido"][j] - data["directo"][j]).clamp(-0.25, 0.25)
            * torch.rand(batch, 1, 1, device=x.device)
            * 0.55
        )
    return z, y[i]


def train(index, data, device, steps=2700, batch=96, limit=145.0):
    start = time.monotonic()
    torch.manual_seed(1740121 + index)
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
