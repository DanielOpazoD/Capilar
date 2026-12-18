"""Segundo reloj causal en densidad óptica relativa con supervisión de prefijos."""

import os

import numpy as np
import torch
from capas66 import save, sha
from torch import nn
from torch.nn import functional as F

from bancos75 import HERE, HOME
from entrenar75 import prepare

GRID = np.arange(38) * 0.25 + 0.50
WEIGHTS = HERE / "cinetica.npz"


def optics(data):
    # Aproximación a la diferencia de densidad óptica en tres bandas, tomando el
    # tono basal del pulpejo como aproximación también al de la falange.
    a = data.astype("f")
    baseline = a[..., 12:15] + 14
    core, ring, shaft = [
        np.log(np.maximum(1, baseline + a[..., k : k + 3]) / np.maximum(1, baseline))
        for k in (0, 3, 6)
    ]
    rgb = core - shaft
    groups = [
        rgb[:, :, :5],
        rgb[:, :, 5:],
        ring[:, :, 5:] - shaft[:, :, 5:],
        a[..., 18:20] / 240,
    ]
    values = []
    for x in groups:
        y = x.mean(2)
        init = (np.cumsum(y, axis=1) / np.arange(1, 39, dtype="f")[None, :, None])[
            :, np.minimum(np.arange(38), 2)
        ]
        projection = (y * init).sum(2, keepdims=True) / (
            (init * init).sum(2, keepdims=True) + 0.00005
        )
        # Al diferenciar log u la escala inicial se cancela mientras u sea positivo.
        u = np.log(projection.clip(0.035, 2))
        prev = u[:, np.maximum(0, np.arange(38) - 3)]
        values.extend(
            (
                y * 8,
                init * 8,
                (y - init * projection) * 20,
                projection,
                (prev - u) / 0.75,
            )
        )
    return np.concatenate(
        values
        + [np.broadcast_to(GRID.astype("f")[None, :, None] / 5 - 1, (len(a), 38, 1))],
        2,
    ).clip(-4, 4)


class Kinetics(nn.Module):
    def __init__(self):
        super().__init__()
        self.start = nn.Linear(42, 40)
        self.layers = nn.ModuleList(
            [
                nn.Sequential(nn.Linear(80, 40), nn.LayerNorm(40), nn.SiLU())
                for _ in range(5)
            ]
        )
        self.end = nn.Linear(40, 4)
        self.register_buffer("grid", torch.tensor(GRID, dtype=torch.float32))

    def forward(self, x):
        h = F.silu(self.start(x))
        for lag, layer in zip((1, 2, 4, 8, 16), self.layers):
            prev = torch.cat((h[:, :1].expand(-1, lag, -1), h[:, :-lag]), 1)
            h = h + 0.55 * layer(torch.cat((h, prev), 2))
        p = self.end(h)
        return torch.stack(
            [
                p[:, :, 0] * 0.20,
                self.grid + F.softplus(p[:, :, 1]),
                p[:, :, 2],
                p[:, :, 3] * 0.1,
            ],
            2,
        )


def objective(model, x, y, truth):
    pred = model(x)
    delta, forecast, vote, rate = pred.unbind(2)
    valid, yes, t = y[:, :3].T
    d = truth[:, :, 13]
    current = valid[:, None]
    w = (
        current
        * yes[:, None]
        * (d > 0.155)
        * (d < 0.70)
        * (model.grid < t[:, None])
        * torch.where(t[:, None] < 6, 2.0, 1.0)
    )

    def avg(v, wt):
        return (v * wt).sum() / wt.expand_as(v).sum().clamp_min(1.0)

    teacher = yes[:, None] * (model.grid >= t[:, None])
    slope = torch.cat((d[:, :1].expand(-1, 3), d[:, :-3]), 1) - d
    return (
        avg((delta - d).abs() / (0.065 + d.abs()), current)
        + 0.62
        * avg(
            F.smooth_l1_loss(
                forecast, t[:, None].expand_as(forecast), reduction="none", beta=0.25
            ),
            w,
        )
        + 0.58
        * avg(
            F.binary_cross_entropy_with_logits(vote, teacher, reduction="none"), current
        )
        + 0.38 * avg((rate - slope).abs() / (0.05 + slope.abs()), current)
    )


def learn(steps=2200):
    torch.manual_seed(75841)
    source = prepare("cpu", HOME)
    for name, data in source.items():
        data[0] = torch.from_numpy(
            np.concatenate([optics(v.numpy()) for v in data[0].split(256)])
        )
        print(name, data[0].shape, flush=True)
    model = Kinetics()
    opt = torch.optim.AdamW(model.parameters(), lr=0.002, weight_decay=0.02)
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=0.002, total_steps=steps, pct_start=0.14
    )
    a = source["entrena"]
    best = float("inf")
    hist = []
    for i in range(steps):
        idx = torch.randint(len(a[0]), (96,))
        opt.zero_grad(set_to_none=True)
        obj = objective(model, *(v[idx] for v in a))
        obj.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        if (i + 1) % 100 == 0:
            with torch.inference_mode():
                score = float(objective(model, *source["verifica"]))
                if score < best:
                    best = score
                    selected = i + 1
                    np.savez_compressed(
                        WEIGHTS,
                        **{
                            k: w.detach().numpy() for k, w in model.state_dict().items()
                        },
                    )
                hist.append(dict(step=i + 1, validation=score))
                print(i + 1, score, flush=True)
    m = load()
    x = source["verifica"][0][:8]
    alt = x.clone()
    alt[:, 13:] = 0.0
    diff = float((m(x)[:, :13] - m(alt)[:, :13]).detach().abs().max())
    assert diff < 1e-6
    save(
        HERE / "Cinetica.json",
        dict(
            sha=sha(WEIGHTS),
            history=hist,
            selected=selected,
            batch=96,
            causalPrefix=diff,
            device="cpu",
            train=7104,
            verification=1248,
        ),
    )


def load():
    model = Kinetics()
    with np.load(WEIGHTS, allow_pickle=False) as z:
        model.load_state_dict({k: torch.from_numpy(v) for k, v in z.items()})
    return model.eval()


if __name__ == "__main__":
    torch.set_num_threads(int(os.getenv("THREADS", "2")))
    learn()
