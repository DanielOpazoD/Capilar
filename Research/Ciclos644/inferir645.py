"""Resumen por toma del cambio que la red atribuye a una recuperación incompleta."""

import hashlib
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

from banco644 import WORK, blocks
from red645 import Single, fingerprint

HERE = Path(__file__).resolve().parent
WEIGHTS = HERE / "nube/pesos"


@lru_cache(None)
def model(i, device):
    path = WEIGHTS / f"color{i}.npz"
    card = json.loads(path.with_suffix(".json").read_bytes())
    record = json.loads((HERE / "nube/Manifest645.json").read_bytes())
    if (
        i not in (0, 1, 2, 3)
        or card["index"] != i
        or card["first"] != 10600000 + 10000 * max(i - 1, 0)
        or card["program"] != record["entrenar645.py"]
        or card["model"] != record["red645.py"]
        or card["input"] != record["sim645.zip"]
        or (card["rankingWeight"] > 0) != bool(i)
        or hashlib.sha256(path.read_bytes()).hexdigest() != card["sha256"]
    ):
        raise ValueError("Pesos o procedencia incompatibles")
    net = Single()
    with np.load(path, allow_pickle=False) as params:
        net.load_state_dict(
            {k: torch.from_numpy(params[k]) for k in params.files}, strict=True
        )
    return net.eval().to(device)


def summarize(nets, ok):
    logits, density, t, phase, parts, signal = (
        torch.stack(group, 1) for group in zip(*nets, strict=True)
    )
    late = density.softmax(2)[:, :, 81:].sum(2)
    full = logits[:, :, 0]
    mixture = logits[:, :, 2]
    rest = 1 - phase[:, :, 90:].mean(2)
    tissue = parts[:, :, :, 0]
    first = tissue[:, :, :3].mean(2)
    last = tissue[:, :, 90:].mean(2)
    residual = last * first / (0.003 + first.square())
    # La comparación ausente se estima en una sola exposición. Un valor
    # próximo a cero no demuestra por sí solo que se alcanzara el 90 %.
    prediction = signal[:, :, 50:, 5].mean(2)
    onset = signal[:, :, :, 4].sigmoid()
    gap = signal[:, :, :, 3] / 10
    defect = gap[:, :, 86:].mean(2)
    light = signal[:, :, :, 0:3].square().mean(3).clamp_min(0).sqrt() / 18
    tail = onset[:, :, 86:].mean(2)
    near = phase[:, :, 79:82].mean(2)
    turn = onset[:, :, 56:76].mean(2)
    features = {
        "ok": ok,
        "t": t.mean(1),
        "minT": t.min(1).values,
        "maxT": t.max(1).values,
        "dt": t.std(1, unbiased=False),
        "score": full.mean(1),
        "worst": full.min(1).values,
        "mix": mixture.mean(1),
        "mixMax": mixture.max(1).values,
        "delay": logits[:, :, 3].mean(1),
        "post8": late.mean(1),
        "maxPost": late.max(1).values,
        "rest": rest.mean(1),
        "maxRest": rest.max(1).values,
        "remain": residual.mean(1),
        "maxDef": residual.max(1).values,
        "left": near.min(1).values,
        "phase": near.mean(1),
        "pair": prediction.mean(1),
        "low": prediction.min(1).values,
        "spread": prediction.std(1, unbiased=False),
        "tail": tail.mean(1),
        "peak": tail.max(1).values,
        "turn": turn.mean(1),
        "contrast": light[:, :, 86:].mean((1, 2)),
        "gap": defect.mean(1),
        "maxGap": defect.max(1).values,
        "gapU": defect.std(1, unbiased=False),
        "middle": gap[:, :, 50:75].mean((1, 2)),
        "range": (tissue.max(1).values - tissue.min(1).values).mean(1),
        "mid": phase[:, :, 36:56].mean((1, 2)),
    }
    return features, parts.mean(1)


@torch.no_grad()
def predict(z, q, pos, device="cpu", compare=False):
    if (
        z.ndim != 4
        or z.shape[1:] != (121, 21, 3)
        or q.shape != z.shape[:-1]
        or pos.shape != (len(z), 121, 2)
    ):
        raise ValueError("Muestras incompatibles")
    z, q, pos = [
        torch.as_tensor(np.ascontiguousarray(m, dtype="f"), device=device)
        for m in (z, q, pos)
    ]
    ok = torch.isfinite(z).all((1, 2, 3)) & torch.isfinite(q).all((1, 2))
    x = fingerprint(
        torch.where(torch.isfinite(z), z, 0.0),
        torch.where(torch.isfinite(q), q, 0.0),
        pos,
    )
    nets = [model(i, device)(x) for i in (1, 2, 3)]
    features, parts = summarize(nets, ok)
    if compare:
        for key, net in zip(
            ("control", "paired"), (model(0, device)(x), nets[0]), strict=True
        ):
            features[key + "Score"] = net[0][:, 0]
            features[key + "Time"] = net[2]
            features[key + "Single"] = net[5][:, 50:, 5].mean(1)
    return {k: v.cpu().numpy() for k, v in features.items()}, parts.cpu().numpy()


def infer(bank):
    device = os.getenv("CAPILAR_645", "cpu")
    data = [predict(*arr, device=device, compare=True)[0] for arr in blocks(bank)]
    vec = {k: np.concatenate([v[k] for v in data]) for k in data[0]}
    output = WORK / f"{bank}_645.npz"
    tmp = output.with_suffix(".tmp.npz")
    np.savez(tmp, **vec)
    tmp.replace(output)
    print(bank, len(vec["ok"]), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        infer(name)
