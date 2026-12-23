"""Aprender el déficit, el final y el tiempo condicional desde una sola película."""

from functools import lru_cache

import numpy as np
import torch
from luz355 import adjusted, representation, settings
from red355 import estimate
from torch import nn

from banco366 import HERE

SEEDS = (36701, 36702, 36703)
ARMS = ("simple", "pares")
BINS = 0.5 + 0.25 * np.arange(38)
DIR = HERE / "pesos"


def input_data(z, delta=0, mask=False):
    cfg = settings()
    x = representation(z, cfg, delta, freeze=mask)
    pred = estimate(x)
    color = adjusted(z, cfg, delta)
    if mask:
        color[:, 26:] = color[:, 25:26]
    units = np.median(color, axis=2)
    signal = color @ np.array([0.74, 0.26])
    scale = np.maximum(2.0, x[:, 0, 34] * 25)[:, None]
    center = np.median(signal, axis=2)
    outer = signal[:, :, 5:].mean(2)
    core = signal[:, :, :5].mean(2)
    diff = np.diff(signal, axis=1, prepend=signal[:, :1])
    previous = signal[:, np.maximum(0, np.arange(38) - 5)]
    refs = z["ref"][:, :, :6].reshape(len(x), 38, 2, 3) @ np.array([-1.0, 0.74, 0.26])
    ext, shaft = refs.transpose(2, 0, 1)
    d = pred["deficit"]
    grid = np.broadcast_to(BINS, d.shape)
    clock = pred["t"][:, None]
    # Incluye la magnitud y cambios locales, sin escalar por la meseta final.
    cols = [
        d,
        np.log1p(15 * d),
        np.gradient(d, axis=1),
        x[:, :, 13],
        x[:, :, 18],
        x[:, :, 19],
        center / scale,
        center,
        core / scale,
        outer / scale,
        (core - outer) / scale,
        units[:, :, 0] / scale,
        units[:, :, 1] / scale,
        (previous - signal).mean(2) / scale,
        (previous > signal).mean(2),
        np.median(abs(diff), 2),
        np.std(signal, axis=2) / scale,
        x[:, :, 34],
        ext,
        shaft,
        ext - shaft,
        np.gradient(ext - shaft, axis=1),
        z["confidence"][:, :, 0],
        grid,
        grid - clock,
        np.tanh((grid - clock) * 1.8),
    ]
    stat = [pred[k] for k in ("t", "sigma", "event", "minimum", "late")] + [
        z[k] for k in ("noise", "snr", "amplitude", "support", "conflict")
    ]
    x = np.stack(cols, 2).astype("f")
    v = np.stack(stat, 1).astype("f")
    assert np.isfinite(x).all() and np.isfinite(v).all()
    return x, v


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        for k, n in (("x", 26), ("v", 10)):
            self.register_buffer(k + "mean", torch.zeros(n))
            self.register_buffer(k + "std", torch.ones(n))
        self.register_buffer("bins", torch.tensor(BINS, dtype=torch.float32))
        self.local = nn.Sequential(nn.Linear(26, 24), nn.SiLU())
        # Dos escalas temporales, con soporte retrospectivo de hasta 2 s.
        self.context = nn.Sequential(
            nn.Linear(24 * 5 + 10, 36), nn.SiLU(), nn.Linear(36, 24), nn.SiLU()
        )
        self.summary = nn.Sequential(
            nn.Linear(24 * 4 + 10, 48),
            nn.SiLU(),
            nn.Dropout(0.12),
            nn.Linear(48, 20),
            nn.SiLU(),
        )
        self.curve = nn.Sequential(nn.Linear(24 + 20, 20), nn.SiLU(), nn.Linear(20, 2))
        self.end = nn.Linear(20, 2)

    def setup(self, x, v):
        self.xmean.copy_(x.mean((0, 1)))
        self.xstd.copy_(x.std((0, 1)).clamp(min=0.01))
        self.vmean.copy_(v.mean(0))
        self.vstd.copy_(v.std(0).clamp(min=0.02))

    def forward(self, x, v):
        q = ((v - self.vmean) / self.vstd).clamp(-4, 4)
        h = self.local(((x - self.xmean) / self.xstd).clamp(-5, 5))
        idx = torch.arange(38)
        h = self.context(
            torch.cat(
                [h[:, (idx + k).clamp(0, 37)] for k in (-8, -2, 0, 2, 8)]
                + [q[:, None].expand(-1, 38, -1)],
                -1,
            )
        )
        g = self.summary(
            torch.cat(
                [
                    h.mean(1),
                    h[:, :8].mean(1),
                    h[:, 24:30].mean(1),
                    h[:, -4:].mean(1),
                    q,
                ],
                1,
            )
        )
        shift, res = self.curve(
            torch.cat((h, g[:, None].expand(-1, 38, -1)), 2)
        ).unbind(-1)
        event, late = self.end(g).unbind(1)
        deficit = x[:, :, 0] + 0.15 * torch.tanh(shift)
        # Distribución condicional con soporte acotado. La masa de detención se estima aparte.
        base = -0.5 * ((self.bins[None] - v[:, :1]) / 1.12) ** 2
        logits = base + res
        prob = logits.softmax(1)
        t = (prob * self.bins).sum(1)
        return {
            "d": deficit,
            "event": event,
            "late": late,
            "t": t,
            "prob": prob,
            "logits": logits,
        }


@lru_cache(None)
def load(arm, seed):
    net = Net()
    with np.load(DIR / f"{arm}{seed}.npz", allow_pickle=False) as f:
        net.load_state_dict({k: torch.from_numpy(f[k]) for k in f})
    return net.eval()


@torch.inference_mode()
def decode(inputs, arm="pares"):
    x, v = [torch.from_numpy(a) for a in inputs]
    pp = [load(arm, s)(x, v) for s in SEEDS]
    z = {k: np.stack([p[k].numpy() for p in pp]) for k in pp[0] if k != "logits"}
    y = {k: u.mean(0) for k, u in z.items()}
    y.update(
        sd=z["t"].std(0),
        minEvent=z["event"].min(0),
        d_sd=z["d"][:, :, -3:].mean(2).std(0),
    )
    y["d"] = y["d"].clip(0, 1)
    y["p8"] = y["prob"][:, 30:].sum(1)
    return y
