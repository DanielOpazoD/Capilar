"""Descomposición en una sola toma. No se leen referencias ni tomas emparejadas."""

import hashlib
import json
import os
import sys
from functools import lru_cache

import numpy as np
import torch

from exposicion623 import observe
from red624 import Joint
from referencia625 import CHECK, FIT, HERE, WORK, blocks


@lru_cache(None)
def network(i, device):
    src = HERE / "nube/pesos" / f"color{i}.npz"
    card = json.loads(src.with_suffix(".json").read_text())
    if (
        card["index"] != i
        or card["supervised"] != bool(i)
        or card["sha256"] != hashlib.sha256(src.read_bytes()).hexdigest()
    ):
        raise ValueError("Pesos de descomposición incompatibles")
    net = Joint()
    with np.load(src, allow_pickle=False) as f:
        net.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files}, strict=True)
    return net.eval().to(device)


@torch.no_grad()
def predict(z, q, pos, device="cpu", ablation=False):
    z, q, pos = [
        torch.as_tensor(np.ascontiguousarray(k, dtype="f"), device=device)
        for k in (z, q, pos)
    ]
    ok = torch.isfinite(z).all((1, 2, 3)) & torch.isfinite(q).all((1, 2))
    # Fallos de entrada permanecen en el denominador. Nunca se les concede lectura.
    x = observe(torch.nan_to_num(z, nan=0, posinf=0, neginf=0), q, pos)
    values = [network(i, device)(x) for i in (1, 2, 3)]
    logit, density, t, phase, sources = [torch.stack(v, 1) for v in zip(*values)]
    mean = sources.mean(1)
    tissue, env, cam = mean.unbind(2)
    raw = x[:, :, 96]
    grid = network(1, device).grid
    weight = density.softmax(2)
    scale = ((weight * (grid - t[:, :, None]).square()).sum(2)).mean(1).sqrt()
    curve = phase.mean(1)
    late = curve[:, 90:].mean(1)
    end = tissue[:, 90:].mean(1)
    start = tissue[:, :3].mean(1)
    near = weight.mean(1)
    closure = mean.sum(2) - raw
    uncertainty = (sources - mean[:, None]).abs().mean((1, 2))
    flag = logit[:, :, 0]
    f = {
        "ok": ok,
        "t": t.mean(1),
        "dt": t.std(1, unbiased=False),
        "scale": scale,
        "score": flag.mean(1),
        "worst": flag.min(1).values,
        "spread": flag.std(1, unbiased=False),
        "tissue": logit[:, :, 1].mean(1),
        "mixed": logit[:, :, 2].mean(1),
        "late": logit[:, :, 3].mean(1),
        "adaptive": logit[:, :, 4].mean(1),
        "rest": 1 - late,
        "phaseDev": (phase - curve[:, None]).abs()[:, :, 60:].mean((1, 2)),
        "first": start,
        "end": end,
        "remain": end * start / (start.square() + 0.004),
        "strength": (curve[:, 90:].mean(1) - curve[:, 75:81].mean(1)),
        "tissueU": uncertainty[:, 0],
        "envU": uncertainty[:, 1],
        "camU": uncertainty[:, 2],
        "mismatch": (tissue - tissue[:, :1] * (1 - curve)).abs().mean(1),
        "closure": closure.abs().mean(1),
        "envPower": env.abs().mean(1),
        "envNear": (env * near).sum(1),
        "camPower": cam.abs().mean(1),
        "camNear": (cam * near).sum(1),
        "camDrift": cam[:, 75:].mean(1) - cam[:, :30].mean(1),
        "peak": near.max(1).values,
        "mode": grid[near.argmax(1)],
    }
    if ablation:
        ref = network(0, device)(x)
        f.update(
            simple=ref[2],
            simpleScore=ref[0][:, 0],
            joint=t[:, 0],
            jointScore=flag[:, 0],
        )
    info = {k: v.cpu().numpy() for k, v in f.items()}
    if (
        not all(np.isfinite(v).all() for v in info.values())
        or not torch.isfinite(mean).all()
    ):
        raise ValueError("Salida de red no finita")
    return info, mean.cpu().numpy()


def infer(bank):
    parts = []
    for args in blocks(bank):
        f, _ = predict(
            *args, device=os.environ.get("CAPILAR_624", "cpu"), ablation=True
        )
        parts.append(f)
    data = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    np.savez(WORK / f"{bank}_625.npz", **data)
    print(bank, len(data["t"]), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(3)
    for name in sys.argv[1:] or FIT + CHECK:
        infer(name)
