"""Una misma función de inferencia para cada toma y para las pruebas agrupadas."""

import hashlib
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from exposicion623 import observe
from referencia625 import FOLLOWUP, TEST
from referencia625 import WORK as BEFORE
from referencia625 import blocks as previous

from banco630 import PLAN, WORK, blocks
from red631 import Spectrum

HERE = Path(__file__).resolve().parent


@lru_cache(None)
def model(index, device):
    path = HERE / "nube/pesos" / f"color{index}.npz"
    card = json.loads(path.with_suffix(".json").read_text())
    manifest = json.loads((HERE / "nube/Manifest631.json").read_text())
    if (
        card["index"] != index
        or card["drift"] != bool(index)
        or card["sha256"] != hashlib.sha256(path.read_bytes()).hexdigest()
        or card["model"] != manifest["red631.py"]
        or card["input"] != manifest["sim631.zip"]
        or card["program"] != manifest["entrenar631.py"]
    ):
        raise ValueError("Pesos o procedencia incompatibles")
    net = Spectrum()
    with np.load(path, allow_pickle=False) as data:
        net.load_state_dict(
            {k: torch.from_numpy(data[k]) for k in data.files}, strict=True
        )
    return net.eval().to(device)


@torch.no_grad()
def predict(z, q, pos, device="cpu", compare=False):
    z, q, pos = [
        torch.as_tensor(np.ascontiguousarray(a, dtype="f"), device=device)
        for a in (z, q, pos)
    ]
    ok = torch.isfinite(z).all((1, 2, 3)) & torch.isfinite(q).all((1, 2))
    x = observe(torch.where(torch.isfinite(z), z, 0.0), q, pos)
    triples = [model(i, device)(x) for i in (1, 2, 3)]
    logit, density, t, phase, components = [torch.stack(v, 1) for v in zip(*triples)]
    # La red sin perturbación cromática no participa en la decisión.
    prob = density.softmax(2)
    grid = model(1, device).grid
    sigma = ((prob * (grid - t[:, :, None]).square()).sum(2)).mean(1).sqrt()
    tissue = components[:, :, :, 0]
    start = tissue[:, :, :3].mean(2)
    end = tissue[:, :, 90:].mean(2)
    deficit = end * start / (start.square() + 0.004)
    residual = 1 - phase[:, :, 90:].mean(2)
    score = logit[:, :, 0]
    light = components[:, :, :, 1].mean(1)
    stats = {
        "ok": ok,
        "t": t.mean(1),
        "dt": t.std(1, unbiased=False),
        "sigma": sigma,
        "score": score.mean(1),
        "worst": score.min(1).values,
        "mixed": logit[:, :, 2].mean(1),
        "late": logit[:, :, 3].mean(1),
        "rest": residual.mean(1),
        "remain": deficit.mean(1),
        "maxRest": residual.max(1).values,
        "maxDef": deficit.max(1).values,
        "first": start.mean(1),
        "last": end.mean(1),
        "light": light[:, 80:].mean(1) - light[:, :4].mean(1),
        "camera": components[:, :, :, 2].mean(1).abs().mean(1),
        "disagreement": (tissue - tissue.mean(1, keepdim=True)).abs().mean((1, 2)),
        "phaseU": phase[:, :, 60:].std(1, unbiased=False).mean(1),
        "closure": (components.sum(3).mean(1) - x[:, :, 96]).abs().mean(1),
        "axis": x[:, 90:, 77].mean(1),
    }
    if compare:
        clean = model(0, device)(x)
        stats.update(
            control=clean[2],
            trained=t[:, 0],
            cleanScore=clean[0][:, 0],
            trainedScore=score[:, 0],
        )
    out = {k: v.cpu().numpy() for k, v in stats.items()}
    if not all(np.isfinite(v).all() for v in out.values()):
        raise ValueError("Cálculo no finito")
    return out, components.mean(1).cpu().numpy()


def inputs(bank):
    if bank in PLAN:
        return WORK
    if bank in TEST + FOLLOWUP:
        return BEFORE
    raise ValueError("Serie desconocida")


def cached(bank):
    src = inputs(bank)

    def load(p):
        with np.load(p, allow_pickle=False) as f:
            return dict(f)

    return (
        load(src / f"{bank}_ref625.npz"),
        load(src / f"{bank}_625.npz"),
        load(WORK / f"{bank}_631.npz"),
    )


def infer(bank):
    data = blocks(bank) if inputs(bank) == WORK else previous(bank)
    parts = [
        predict(*args, device=os.getenv("CAPILAR_631", "cpu"), compare=True)[0]
        for args in data
    ]
    merged = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    np.savez(WORK / f"{bank}_631.npz", **merged)
    print(bank, len(merged["t"]), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(3)
    for name in sys.argv[1:]:
        infer(name)
