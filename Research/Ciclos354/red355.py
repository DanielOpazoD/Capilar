"""Red de déficit, recuperación, duración condicional y categoría prolongada."""

from functools import lru_cache

import numpy as np
import torch
from red345 import Block
from torch import nn

from banco354 import HERE
from luz355 import representation

SEEDS = (35501, 35502, 35503)
ARMS = ("conjunta", "control")


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer("mu", torch.zeros(1, 1, 36))
        self.register_buffer("sd", torch.ones(1, 1, 36))
        self.register_buffer("grid", torch.linspace(-1.0, 1.0, 38)[None, None])
        self.encoder = nn.Sequential(
            nn.Conv1d(37, 32, 1), nn.SiLU(), *[Block(32, d) for d in [1, 2, 4, 8, 4]]
        )
        self.trace = nn.Conv1d(32, 2, 1)
        self.recovered = nn.Sequential(
            nn.Linear(96, 32), nn.SiLU(), nn.Dropout(0.1), nn.Linear(32, 1)
        )
        self.slow = nn.Sequential(
            nn.Linear(96, 32), nn.SiLU(), nn.Dropout(0.1), nn.Linear(32, 1)
        )

    def normalize(self, x):
        self.mu.copy_(x.mean((0, 1), keepdim=True))
        self.sd.copy_(x.std((0, 1), keepdim=True).clamp(min=0.03))

    def forward(self, x):
        x = ((x - self.mu) / self.sd).clamp(-5, 5).transpose(1, 2)
        h = self.encoder(torch.cat([x, self.grid.expand(len(x), 1, -1)], dim=1))
        d, after = self.trace(h).unbind(1)
        v = torch.cat([h.mean(2), h[:, :, -8:].mean(2), h[:, :, :6].mean(2)], 1)
        return {
            "d": d,
            "after": after,
            "t": 0.375 + 0.25 * after.sigmoid().sum(1),
            "event": self.recovered(v)[:, 0],
            "late": self.slow(v)[:, 0],
        }


@lru_cache
def models(arm):
    nets = []
    for s in SEEDS:
        net = Net()
        with np.load(HERE / f"pesos/{arm}{s}.npz", allow_pickle=False) as f:
            net.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files})
        nets.append(net.eval())
    return nets


@torch.inference_mode()
def estimate(x, arm="conjunta"):
    out = []
    for net in models(arm):
        pred = net(torch.as_tensor(x, dtype=torch.float32))
        out.append({k: pred[k].numpy() for k in ("d", "event", "late", "t")})
    z = {k: np.stack([p[k] for p in out]) for k in out[0]}
    return {
        "t": z["t"].mean(0),
        "sigma": z["t"].std(0),
        "event": z["event"].mean(0),
        "minimum": z["event"].min(0),
        "late": z["late"].mean(0),
        "deficit": np.expm1(np.log(16) * z["d"].mean(0).clip(0, 1)) / 15,
    }


def predict(z, cfg, diagnostics=False):
    torch.set_num_threads(1)
    x = representation(z, cfg)
    a = estimate(x)
    hi = estimate(representation(z, cfg, 0.9))
    lo = estimate(representation(z, cfg, -0.9))
    a.update(
        low=np.minimum.reduce([r["t"] for r in (a, hi, lo)]),
        high=np.maximum.reduce([r["t"] for r in (a, hi, lo)]),
        support=np.minimum.reduce([r["minimum"] for r in (a, hi, lo)]),
        low8=np.minimum.reduce([r["late"] for r in (a, hi, lo)]),
        high8=np.maximum.reduce([r["late"] for r in (a, hi, lo)]),
    )
    if diagnostics:
        a.update(
            control=estimate(x, "control")["t"],
            hidden=estimate(representation(z, cfg, freeze=True))["event"],
        )
    return a
