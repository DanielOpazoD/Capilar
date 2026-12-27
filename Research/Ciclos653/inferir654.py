"""Inferencia por exposición, sin parámetros del simulador ni imágenes de referencia."""

import hashlib
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from inferir645 import summarize

from banco653 import WORK, blocks
from red654 import Single, fingerprint

HERE = Path(__file__).resolve().parent
WEIGHTS = HERE / "nube/pesos"


@lru_cache(None)
def model(i, device):
    path = WEIGHTS / f"color{i}.npz"
    card = json.loads(path.with_suffix(".json").read_bytes())
    sources = json.loads((HERE / "nube/Manifest654.json").read_bytes())
    if (
        i not in range(4)
        or card["index"] != i
        or card["regional"] != bool(i % 2)
        or card["first"] != 12000000 + (i // 2) * 20000
        or card["seed"] != 101654 + i // 2
        or card["program"] != sources["entrenar654.py"]
        or card["model"] != sources["red654.py"]
        or card["input"] != sources["sim654.zip"]
        or hashlib.sha256(path.read_bytes()).hexdigest() != card["sha256"]
    ):
        raise ValueError("Red incompatible o incompleta")
    net = Single()
    with np.load(path, allow_pickle=False) as params:
        net.load_state_dict(
            {k: torch.from_numpy(params[k]) for k in params.files}, strict=True
        )
    return net.eval().to(device)


def inputs(z, q, pos, device):
    if (
        z.shape[1:] != (121, 21, 3)
        or q.shape != z.shape[:-1]
        or pos.shape != (len(z), 121, 2)
    ):
        raise ValueError("Dimensiones de la captura")
    z, q, pos = [
        torch.as_tensor(np.ascontiguousarray(v, dtype="f"), device=device)
        for v in (z, q, pos)
    ]
    ok = torch.isfinite(z).all((1, 2, 3)) & torch.isfinite(q).all((1, 2))
    return fingerprint(
        torch.where(torch.isfinite(z), z, 0.0),
        torch.where(torch.isfinite(q), q, 0.0),
        pos,
    ), ok


@torch.no_grad()
def maps(z, q, pos, device="cpu"):
    """Media por brazo con 13 zonas y tres cambios logarítmicos por zona."""
    x, _ = inputs(z, q, pos, device)
    return tuple(
        ((model(j, device)(x)[-1] + model(j + 2, device)(x)[-1]) * 0.5).cpu().numpy()
        for j in (0, 1)
    )


def describe(nets, x, ok):
    out, parts = summarize([v[:6] for v in nets], ok)
    m1, m2 = (v[-1] for v in nets)
    fixed = (m1 + m2) * 0.5
    start = fixed[:, :3].mean(1, keepdim=True)
    norm = start.square().sum(3)
    ratio = (fixed * start).sum(3) / (norm + 0.005)
    center = ratio.mean(2)
    spread = ratio.std(2, unbiased=False)
    uncertain = (m1 - m2).abs().mean((2, 3))
    orth = (fixed - ratio.unsqueeze(3) * start).square().mean((2, 3)).sqrt()
    s = fixed.mean(2)
    residual = (s * s[:, :3].mean(1, keepdim=True)).sum(2) / (
        s[:, :3].mean(1).square().sum(1, keepdim=True) + 0.005
    )
    under = (center <= 0.1).float().unfold(1, 5, 1).sum(2)
    sustained = (center[:, :97] <= 0.1) & (under >= 4)
    clock = (
        torch.where(sustained, torch.arange(97, device=x.device) / 10, 10.1)
        .min(1)
        .values
    )
    rg = s[:, :, 0]
    out.update(
        fixedTime=clock,
        fixed8=center[:, 78:83].mean(1),
        fixedEnd=center[:, 88:].mean(1),
        fixedWorst=ratio[:, 88:].mean(1).max(1).values,
        fixedSlope=center[:, 70:80].mean(1) - center[:, 90:].mean(1),
        axialEnd=residual[:, 88:].mean(1),
        spatial8=spread[:, 74:82].mean(1),
        spatialEnd=spread[:, 88:].mean(1),
        uncertainty=uncertain.mean(1),
        uncertaintyEnd=uncertain[:, 85:].mean(1),
        fixedEnergy=norm.mean((1, 2)),
        normalEnd=orth[:, 88:].mean(1),
        normalMiddle=orth[:, 36:66].mean(1),
        rgError=(rg - parts[:, :, 0]).abs().mean(1),
        rgTail=(rg[:, 88:] - parts[:, 88:, 0]).abs().mean(1),
        lightChange=(x[:, 75:85, 96] - rg[:, 75:85]).mean(1),
        lightEnd=(x[:, 90:, 96] - rg[:, 90:]).mean(1),
        fixedTurn=(center[:, 10:] - 2 * center[:, 5:-5] + center[:, :-10])
        .abs()
        .mean(1),
    )
    return out, parts, fixed


@torch.no_grad()
def predict(z, q, pos, device="cpu", compare=False):
    x, ok = inputs(z, q, pos, device)
    out, parts, fixed = describe([model(i, device)(x) for i in (1, 3)], x, ok)
    if compare:
        control, _, _ = describe([model(i, device)(x) for i in (0, 2)], x, ok)
        for key in ("t", "score", "fixedTime", "spatialEnd", "rgTail", "fixedEnd"):
            out["control_" + key] = control[key]
    return (
        {k: v.cpu().numpy() for k, v in out.items()},
        parts.cpu().numpy(),
        fixed.cpu().numpy(),
    )


def infer(bank):
    data = [
        predict(*args, device=os.getenv("CAPILAR_654", "cpu"), compare=True)[0]
        for args in blocks(bank)
    ]
    dest = WORK / f"{bank}_654.npz"
    tmp = dest.with_suffix(".tmp.npz")
    np.savez(tmp, **{k: np.concatenate([x[k] for x in data]) for k in data[0]})
    tmp.replace(dest)
    print(bank, len(data), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        infer(name)
