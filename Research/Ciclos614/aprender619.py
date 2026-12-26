"""Pares de exposición de desarrollo. No usa los bancos de evaluación ni su procesador."""

import json
import os

import numpy as np
import torch
import torch.nn.functional as F

from camara619 import Adaptation, fingerprints
from inferir616 import FIT, HERE, PRIOR, WORK


def perturb(z, rng):
    # Respuesta de dos memorias, una local por zona y otra global.
    obs = z.astype("f", copy=True)
    x = obs[:, 20:]
    n = len(z)
    amount = rng.uniform(0.05, 0.36, (n, 1, 1))
    amount = (
        amount
        * np.column_stack(
            (np.ones(n), rng.uniform(0.8, 1.2, n), rng.uniform(0.35, 1.4, n))
        )[:, None, :]
    )
    local = rng.uniform(0.45, 1, (n, 1, 1))
    fast, slow = [
        -np.expm1(-0.1 / rng.uniform(lo, hi, (n, 1, 1)))
        for lo, hi in [(0.18, 1.2), (1.2, 3.2)]
    ]
    portion = rng.uniform(0.05, 0.95, (n, 1, 1))
    a = np.zeros_like(x[:, 0])
    b = a.copy()
    for i in range(x.shape[1]):
        sample = x[:, i].copy()
        neighbor = sample.mean(axis=1, keepdims=True)
        feedback = local * sample + (1 - local) * neighbor
        x[:, i] -= np.clip((a * portion + b * (1 - portion)) * amount, -0.7, 0.7)
        a += (feedback - a) * fast
        b += (feedback - b) * slow
    return obs


def data(bank):
    if bank not in FIT:
        raise ValueError("Solo se permiten familias de desarrollo")
    rows = json.loads((PRIOR / f"{bank}.json").read_text())
    # Objetivo pareado en recuperaciones y cruces tardíos. La causa no se entrega a la red.
    mask = np.array(
        [r["caso"] in ("llega", "pendiente") and not r.get("fallo") for r in rows]
    )
    at = 0
    for p in sorted((PRIOR / bank).glob("raw*.npz")):
        with np.load(p) as f:
            z, q, pos = [f[k] for k in ("z", "q", "pos")]
        take = mask[at : at + len(z)]
        at += len(z)
        if take.any():
            yield z[take], q[take], pos[take]
    assert at == len(rows)


def pairs():
    rng = np.random.default_rng(619)
    device = os.environ.get("CAPILAR_616", "cpu")
    result = []
    for bank in FIT:
        for z, q, pos in data(bank):
            ref = fingerprints(z, q, pos, device)
            result.append((ref, np.zeros(len(z)), np.zeros(len(z))))
            for _ in range(2):
                x = fingerprints(perturb(z, rng), q, pos, device)
                result.append((x, np.ones(len(z)), ref[:, 0] - x[:, 0]))
        print(bank, len(result), flush=True)
    x, changed, y = map(np.concatenate, zip(*result))
    np.savez(WORK / "entrena619.npz", x=x, changed=changed, y=y)


def train():
    with np.load(WORK / "entrena619.npz") as f:
        x, changed, y = f["x"], f["changed"], f["y"]
    mu = x.mean(0)
    scale = x.std(0).clip(0.002)
    a, labels, target = [
        torch.as_tensor(v, dtype=torch.float32)
        for v in (((x - mu) / scale).clip(-5, 5), changed, y.clip(-0.5, 0.85))
    ]
    print(len(a), "entradas", flush=True)
    w = {"mu": mu, "scale": scale}
    for i in range(4):
        torch.manual_seed(6190 + i)
        net = Adaptation(len(mu))
        optimizer = torch.optim.AdamW(net.parameters(), lr=0.002, weight_decay=0.02)
        for epoch in range(36):
            if epoch in (23, 32):
                optimizer.param_groups[0]["lr"] *= 0.35
            for j in torch.randperm(len(x)).split(384):
                r = net(a[j])
                c = F.binary_cross_entropy_with_logits(r[:, 0], labels[j])
                shift = F.smooth_l1_loss(
                    r[:, 1], target[j], beta=0.08, reduction="none"
                )
                loss = c * 0.18 + (shift * (2 - labels[j])).mean()
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
        w.update({f"{i}.{k}": v.numpy() for k, v in net.state_dict().items()})
        print(i, "ajustado", flush=True)
    np.savez(HERE / "Camara619.npz", **w)


if __name__ == "__main__":
    torch.set_num_threads(3)
    pairs()
    train()
