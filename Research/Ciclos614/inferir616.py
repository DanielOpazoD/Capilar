"""Predicción por toma. Las curvas ideales y los identificadores no entran al lector."""

import hashlib
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

from geometria614 import describe
from red615 import Clock

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos614"
PRIOR = WORK.parent / "ciclos608"
FIT = (
    "principal612",
    "luces612",
    "copias612",
    "swift612",
    "consistencia612",
    "cambio612",
)
CHECK = ("centralR", "luzR", "parR", "swiftR")
PESOS = HERE / "nube/pesos"


@lru_cache(None)
def network(index, device):
    src = PESOS / f"color{index}.npz"
    meta = json.loads(src.with_suffix(".json").read_text())
    if (
        meta["index"] != index
        or meta["spatial"] != (index > 0)
        or meta["sha256"] != hashlib.sha256(src.read_bytes()).hexdigest()
    ):
        raise ValueError("Pesos incompatibles")
    net = Clock(spatial=meta["spatial"])
    with np.load(src, allow_pickle=False) as f:
        net.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files}, strict=True)
    return net.eval().to(device)


@torch.no_grad()
def predict(z, q, pos, device="cpu", ablation=False, camera=False):
    a = describe(
        *[
            torch.from_numpy(np.ascontiguousarray(v, dtype=np.float32)).to(device)
            for v in [z, q, pos]
        ]
    )
    values = [network(i, device)(a) for i in (1, 2, 3)]
    logit, density, clock, phase, color = [torch.stack(t, 1) for t in zip(*values)]
    grid = network(1, device).grid
    prob = density.softmax(-1)
    # Anchura interna del reloj y variación entre redes miden incertidumbres distintas.
    scale = (prob * (grid - clock[:, :, None]).square()).sum(-1).mean(1).sqrt()
    event = logit[:, :, 0]
    # Coherencia del color frente a la curva y la firma de la compresión.
    avg = phase.mean(1)
    clean = color.mean(1)
    anchor = clean[:, :1]
    remainder = (clean - anchor * (1 - avg)).abs()
    disagreement = (phase - phase.mean(1, keepdim=True)).abs().mean(1)
    features = {
        "t": clock.mean(1),
        "dt": clock.std(1, unbiased=False),
        "scale": scale,
        "mode": grid[prob.mean(1).argmax(1)],
        "support": event.mean(1),
        "worst": event.min(1).values,
        "tissue": logit[:, :, 1].mean(1),
        "mixed": logit[:, :, 2].mean(1),
        "late": logit[:, :, 3].mean(1),
        "spread": event.std(1, unbiased=False),
        "residual": 1 - avg[:, 90:].mean(1),
        "uncertainty": disagreement[:, 55:].mean(1),
        "offaxis": remainder[:, 55:].mean(1),
        "initial": anchor[:, 0],
        "final": clean[:, 90:].mean(1),
        "prior": a[:, 90:, 77].mean(1),
        "rs": a[:, 65:, 84:].abs().mean((1, 2)),
        "r0": a[:, :40, 84:].abs().mean((1, 2)),
        "motion": a[:, :, 74:76].abs().mean((1, 2)),
        "angle": a[:, :, 80:84].abs().mean((1, 2)),
        "drift": (a[:, 90:, :3].mean(1) - a[:, 70:80, :3].mean(1)).norm(dim=1),
    }
    if camera:
        from camara619 import compact_signal

        features["camera"] = compact_signal(a, values)
    if ablation:
        base = network(0, device)(a)
        features.update(
            flat=base[2],
            spatial=clock[:, 0],
            flatScore=base[0][:, 0],
            spatialScore=event[:, 0],
        )
    out = {k: v.cpu().numpy() for k, v in features.items()}
    if not all(np.isfinite(v).all() for v in out.values()):
        raise ValueError("Señal no finita")
    return out


def infer(name):
    src = PRIOR if name in FIT + CHECK else WORK
    paths = sorted((src / name).glob("raw*.npz"))
    if not paths:
        raise FileNotFoundError(name)
    batches = []
    for path in paths:
        with np.load(path) as raw:
            z, q, p = [raw[k] for k in ["z", "q", "pos"]]
        for i in range(0, len(z), 192):
            sel = slice(i, i + 192)
            batches.append(
                predict(
                    z[sel], q[sel], p[sel], os.environ.get("CAPILAR_616", "cpu"), True
                )
            )
    res = {k: np.concatenate([b[k] for b in batches]) for k in batches[0]}
    np.savez(WORK / f"{name}_616.npz", **res)
    print(name, len(res["t"]), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(3)
    for name in sys.argv[1:] or FIT + CHECK:
        infer(name)
