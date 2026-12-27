"""Lectura del reloj limitado y los tres relojes extendidos, una exposición por toma."""

import hashlib
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

from banco637 import WORK, blocks
from red638 import Witness, fingerprint

HERE = Path(__file__).resolve().parent
WEIGHTS = HERE / "nube/pesos"


@lru_cache(None)
def model(i, device):
    dest = WEIGHTS / f"color{i}.npz"
    card = json.loads(dest.with_suffix(".json").read_bytes())
    record = json.loads((HERE / "nube/Manifest638.json").read_bytes())
    if (
        i not in (0, 1, 2, 3)
        or card["index"] != i
        or card["first"] != 10400000 + max(0, i - 1) * 8000
        or card["model"] != record["red638.py"]
        or card["program"] != record["entrenar638.py"]
        or card["input"] != record["sim638.zip"]
        or card["sha256"] != hashlib.sha256(dest.read_bytes()).hexdigest()
        or (card["lateWeight"] > 0) != bool(i)
    ):
        raise ValueError("Origen incompatible con la red 638")
    net = Witness()
    with np.load(dest, allow_pickle=False) as data:
        net.load_state_dict(
            {k: torch.from_numpy(data[k]) for k in data.files}, strict=True
        )
    return net.eval().to(device)


@torch.no_grad()
def predict(z, q, pos, device="cpu", compare=False):
    """Devuelve evidencia interna. Las fechas tardías no autorizan una cifra."""
    z, q, pos = [
        torch.as_tensor(np.ascontiguousarray(w, dtype="f"), device=device)
        for w in (z, q, pos)
    ]
    ok = torch.isfinite(z).all((1, 2, 3)) & torch.isfinite(q).all((1, 2))
    x = fingerprint(
        torch.where(torch.isfinite(z), z, 0.0),
        torch.where(torch.isfinite(q), q, 0.0),
        pos,
    )
    nets = [model(i, device)(x) for i in (1, 2, 3)]
    logits, density, t, phase, parts, trace = (
        torch.stack(v, 1) for v in zip(*nets, strict=True)
    )
    grid = model(1, device).grid
    scores = logits[:, :, 0]
    mixed = logits[:, :, 2]
    late = logits[:, :, 3]
    mass = density.softmax(2)
    over = mass[:, :, 81:].sum(2)
    sigma = (mass * (t[:, :, None] - grid).square()).sum(2).mean(1).sqrt()
    # Fase estimada independientemente de la distribución de fechas.
    at8 = phase[:, :, 79:82].mean(2)
    end = phase[:, :, 90:].mean(2)
    slope = (phase[:, :, 85:91].mean(2) - phase[:, :, 70:76].mean(2)) / 1.5
    tissue = parts[:, :, :, 0]
    first = tissue[:, :, :3].mean(2)
    last = tissue[:, :, 90:].mean(2)
    deficit = first * last / (first.square() + 0.003)
    shift = trace.sigmoid()
    tail = shift[:, :, 86:].mean(2)
    near = (grid - t[:, :, None]).abs() <= 0.6
    watch = (shift * near).sum(2) / near.sum(2).clamp_min(1)
    # Residuos transversales en el sistema cromático definido al inicio.
    transverse = x[:, :, 127:130]
    early = transverse[:, 4:20].mean(1)
    final = transverse[:, 86:].mean(1)
    names = {
        "ok": ok,
        "t": t.mean(1),
        "dt": t.std(1, unbiased=False),
        "sigma": sigma,
        "score": scores.mean(1),
        "worst": scores.min(1).values,
        "mixed": mixed.mean(1),
        "mixedU": mixed.std(1, unbiased=False),
        "late": late.mean(1),
        "post8": over.mean(1),
        "maxPost": over.max(1).values,
        "at8": at8.mean(1),
        "slope": slope.mean(1),
        "slopeU": slope.std(1, unbiased=False),
        "low8": at8.min(1).values,
        "rest": 1 - end.mean(1),
        "maxRest": 1 - end.min(1).values,
        "remain": deficit.mean(1),
        "maxDef": deficit.max(1).values,
        "watch": watch.mean(1),
        "tail": tail.mean(1),
        "peak": tail.max(1).values,
        "change": (final - early).abs().mean(1),
        "orth": final.abs().mean(1),
        "strength": first.abs().mean(1),
        "disagreement": tissue.std(1, unbiased=False).mean(1),
        "closure": (parts.sum(3).mean(1) - x[:, :, 96]).abs().mean(1),
        "sensor": parts[:, :, :, 2].mean(1).abs().mean(1),
        "phaseU": phase[:, :, 65:].std(1, unbiased=False).mean(1),
        "maxTime": t.max(1).values,
        "minTime": t.min(1).values,
        "cos": x[:, 91:, 125].mean(1),
    }
    if compare:
        control = model(0, device)(x)
        names.update(
            control=control[2],
            trained=t[:, 0],
            controlScore=control[0][:, 0],
            trainedScore=scores[:, 0],
        )
    out = {k: v.cpu().numpy() for k, v in names.items()}
    if not all(np.isfinite(v).all() for v in out.values()):
        raise ValueError("Salida no finita en el reloj extendido")
    return out, parts.mean(1).cpu().numpy()


def infer(bank):
    device = os.getenv("CAPILAR_638", "cpu")
    parts = [predict(*args, device=device, compare=True)[0] for args in blocks(bank)]
    merged = {k: np.concatenate([r[k] for r in parts]) for k in parts[0]}
    temp = WORK / f"{bank}_tmp638.npz"
    np.savez(temp, **merged)
    temp.replace(WORK / f"{bank}_638.npz")
    print(bank, len(merged["ok"]), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(3)
    for name in sys.argv[1:]:
        infer(name)
