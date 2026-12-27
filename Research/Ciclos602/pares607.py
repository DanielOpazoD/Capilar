"""Contraste de una recuperación con su compensación óptica. En lectura la red ve una sola toma."""

import json
import sys
from functools import lru_cache

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from datos602 import HERE, WORK
from fase604 import phase
from red604 import DEVICE, inputs, norm, rows, tensors, transform


def features(x, c, q):
    # Estimar el vector de desblanqueamiento durante la fase temprana.
    diff = x[:, :, :3] - x[:, :, 4:7]
    axis = diff[:, :3].mean(1)
    axis /= np.linalg.norm(axis, axis=1, keepdims=True).clip(0.1)
    off = diff - (diff * axis[:, None]).sum(2, keepdims=True) * axis[:, None]
    # Buscar un cambio de espectro en la fase de menor contraste.
    fields = np.concatenate(
        [off, diff, x[:, :, [4, 6, 11, 13, 16, 30, 31, 49, 50, 51, 55, 56, 57]]], 2
    )
    blocks = fields[:, 1:].reshape(len(x), 20, 5, -1)
    y = np.concatenate([fields[:, :1], blocks.mean(2)], 1)
    velocity = np.diff(y, axis=1, prepend=y[:, :1])
    noise = np.maximum(0.003, np.median(blocks.std(2), axis=1, keepdims=True))
    v = velocity / noise
    residual = y / noise
    curvature = np.diff(v, axis=1, prepend=v[:, :1])
    b = phase(x, q[:, 8])
    return np.concatenate(
        [b, c, np.arcsinh(residual), np.arcsinh(v), np.arcsinh(curvature)], 2
    ).astype("f")


class Compare(nn.Module):
    def __init__(self, size):
        super().__init__()
        self.enc = nn.Sequential(
            nn.Linear(size, 96), nn.SiLU(), nn.Linear(96, 64), nn.SiLU()
        )
        self.time = nn.Sequential(
            nn.Linear(21, 24), nn.SiLU(), nn.Linear(24, 8), nn.SiLU()
        )
        self.head = nn.Sequential(
            nn.Linear(512, 96), nn.SiLU(), nn.Dropout(0.14), nn.Linear(96, 1)
        )

    def forward(self, x):
        return self.head(self.time(self.enc(x).transpose(1, 2)).flatten(1)).flatten()


def paired(name):
    if name not in ("aprende", "amplia", "valida"):
        raise ValueError("Reservado")
    meta = rows(name)
    good = np.flatnonzero([r["caso"] == "llega" for r in meta])
    bad = np.flatnonzero([r["caso"] == "mixta" for r in meta])
    assert all(
        meta[i]["grupo"] == meta[j]["grupo"] for i, j in zip(good, bad, strict=True)
    )
    x, c, r = inputs(name)
    idx = np.column_stack([good, bad]).flatten()
    return np.concatenate(
        [features(x[a], c[a], r["f"][a]) for a in np.array_split(idx, 12)]
    )


def loss(z):
    a, b = z.reshape(-1, 2).unbind(1)
    return (F.softplus(-a) + F.softplus(b) + 0.75 * F.softplus(0.4 - a + b)).mean()


def fit():
    x = np.concatenate([paired("aprende"), paired("amplia")])
    v = paired("valida")
    scale = norm(x)
    x, v = tensors(transform(x, scale), transform(v, scale))
    for fold in range(3):
        torch.manual_seed(607100 + fold)
        net = Compare(x.shape[2]).to(DEVICE)
        opt = torch.optim.AdamW(net.parameters(), lr=0.0014, weight_decay=0.02)
        best = np.inf
        for j in range(1, 1701):
            if j in (850, 1350):
                opt.param_groups[0]["lr"] *= 0.35
            idx = torch.randint(len(x) // 2, (96,), device=DEVICE) * 2
            xx = x[torch.stack((idx, idx + 1), 1).flatten()]
            net.train()
            opt.zero_grad(set_to_none=True)
            err = loss(net(xx))
            err.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
            if j % 100 == 0:
                net.eval()
                with torch.no_grad():
                    score = loss(net(v)).item()
                if score < best:
                    best = score
                    step = j
                    weights = {
                        k: a.detach().cpu().numpy().copy()
                        for k, a in net.state_dict().items()
                    }
        path = HERE / "pesos" / f"par{fold}.npz"
        np.savez(path, scale=scale, **weights)
        path.with_suffix(".json").write_text(
            json.dumps(
                {
                    "fold": fold,
                    "selected": step,
                    "loss": best,
                    "pairs": len(x) // 2,
                    "device": DEVICE,
                },
                indent=2,
            )
            + "\n"
        )
        print(fold, step, best, flush=True)


@lru_cache(None)
def load(fold):
    with np.load(HERE / "pesos" / f"par{fold}.npz") as f:
        scale = f["scale"]
        m = Compare(scale.shape[1])
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f if k != "scale"})
    return m.eval().to(DEVICE), scale


@torch.inference_mode()
def predict(x, c, q):
    y = features(x, c, q)
    scores = []
    for i in range(3):
        m, s = load(i)
        scores.append(m(*tensors(transform(y, s))).sigmoid().cpu().numpy())
    return np.mean(scores, 0)


def infer(name):
    x, c, r = inputs(name)
    prob = np.concatenate(
        [
            predict(x[i : i + 512], c[i : i + 512], r["f"][i : i + 512])
            for i in range(0, len(x), 512)
        ]
    )
    np.save(WORK / (name + "_par.npy"), prob)
    print(name, len(prob), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name == "train":
            fit()
        else:
            infer(name)
