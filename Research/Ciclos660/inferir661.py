"""Estimación sin clasificar manualmente la cámara, el tejido o el tipo de luz."""

import hashlib
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

from red661 import Specialist, fingerprint

HERE = Path(__file__).resolve().parent
ROOT = HERE / "nube"
FIELDS = (
    "tissue",
    "tissueMin",
    "tissueMax",
    "shadow",
    "shine",
    "far",
    "turn",
    "glareDisagreement",
    "relative",
    "limited",
    "late",
    "alternative",
    "relativeMin",
    "relativeMax",
    "full",
    "entropy",
    "t",
    "tMin",
    "tMax",
    "dt",
    "post",
    "postMax",
    "onset",
    "onsetPeak",
    "p8",
    "pEnd",
    "halt8",
    "haltEnd",
    "split",
    "split8",
    "splitEnd",
    "levelSD",
    "floorSD",
    "accel",
    "early",
    "tailChange",
    "speed",
    "deceleration",
)


@lru_cache(None)
def model(i, device):
    path = ROOT / f"pesos/color{i}.npz"
    card = json.loads(path.with_suffix(".json").read_bytes())
    sources = json.loads((ROOT / "Manifest661.json").read_bytes())
    if (
        i not in range(4)
        or card["index"] != i
        or card["competing"] != bool(i % 2)
        or card["first"] != 13110000 + (i // 2) * 20000
        or card["seed"] != 101661 + i // 2
        or card["program"] != sources["entrenar661.py"]
        or card["model"] != sources["red661.py"]
        or card["input"] != sources["sim661.zip"]
        or hashlib.sha256(path.read_bytes()).hexdigest() != card["sha256"]
    ):
        raise ValueError("Pesos o programa de entrenamiento inesperados")
    net = Specialist(i % 2 == 0)
    with np.load(path, allow_pickle=False) as h:
        net.load_state_dict({k: torch.from_numpy(h[k]) for k in h}, strict=True)
    return net.eval().to(device)


def difference(arr):
    return arr[:, 0] - arr[:, 1:].logsumexp(1)


@torch.no_grad()
def predict(z, q, pos, device="cpu"):
    if (
        z.shape[1:] != (121, 21, 3)
        or q.shape != z.shape[:-1]
        or pos.shape != (len(z), 121, 2)
    ):
        raise ValueError("Captura incompatible")
    z, q, pos = [
        torch.as_tensor(np.ascontiguousarray(x, dtype="f"), device=device)
        for x in (z, q, pos)
    ]
    ok = torch.isfinite(z).all((1, 2, 3)) & torch.isfinite(q).all((1, 2))
    x = fingerprint(
        torch.where(torch.isfinite(z), z, 0.0),
        torch.where(torch.isfinite(q), q, 0.0),
        pos,
    )
    optics = [model(i, device)(x) for i in (0, 2)]
    tissue = torch.stack([difference(a) for a in optics], 1)
    vs = sum(a[:, 0:1] - a[:, 1:] for a in optics) * 0.5
    logits, curves, partial, split, density, ts = (
        torch.stack(pair, 1)
        for pair in zip(*[model(i, device)(x) for i in (1, 3)], strict=True)
    )
    relative = logits[:, :, 0] - logits[:, :, 2]
    full = logits[:, :, 0] - logits[:, :, 1:].logsumexp(2)
    arrival = curves.mean(1)
    halt = partial.mean(1)
    gap = arrival - halt
    flux = arrival[:, 5:] - arrival[:, :-5]
    late = density.softmax(2)[:, :, 81:].sum(2)
    on = split.sigmoid()[:, :, 65:].mean(2)
    events = logits.mean(1)
    entropy = -(events.softmax(1) * events.log_softmax(1)).sum(1)
    columns = [
        tissue.mean(1),
        tissue.min(1).values,
        tissue.max(1).values,
        *vs.unbind(1),
        tissue.std(1, unbiased=False),
        relative.mean(1),
        events[:, 0] - events[:, 1],
        events[:, 0] - events[:, 3],
        events[:, 2] - events[:, 3],
        relative.min(1).values,
        relative.max(1).values,
        full.mean(1),
        entropy,
        ts.mean(1),
        ts.min(1).values,
        ts.max(1).values,
        ts.std(1, unbiased=False),
        late.mean(1),
        late.max(1).values,
        on.mean(1),
        on.max(1).values,
        arrival[:, 78:83].mean(1),
        arrival[:, 89:].mean(1),
        halt[:, 78:83].mean(1),
        halt[:, 89:].mean(1),
        gap.mean(1),
        gap[:, 78:83].mean(1),
        gap[:, 89:].mean(1),
        curves.std(1, unbiased=False).mean(1),
        partial.std(1, unbiased=False).mean(1),
        (flux[:, 5:] - flux[:, :-5]).abs().mean(1),
        arrival[:, 15:35].mean(1),
        arrival[:, 87:].mean(1) - arrival[:, 68:78].mean(1),
        flux[:, 65:].mean(1),
        flux[:, 65:81].mean(1) - flux[:, 81:].mean(1),
    ]
    values = torch.stack(columns, 1).cpu().numpy()
    features = dict(zip(FIELDS, values.T, strict=True))
    features["ok"] = ok.cpu().numpy() & np.isfinite(values).all(1)
    # Las dos curvas son hipótesis. La salida no confirma el T90 por sí sola.
    return features, torch.stack(
        (arrival, halt, split.sigmoid().mean(1)), 2
    ).cpu().numpy()


def infer(bank, device):
    from banco660 import WORK, blocks

    rows = [predict(*args, device=device)[0] for args in blocks(bank)]
    dest = WORK / f"{bank}_661.npz"
    temp = dest.with_suffix(".tmp.npz")
    np.savez(temp, **{k: np.concatenate([r[k] for r in rows]) for k in rows[0]})
    temp.replace(dest)
    print(bank, flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for bank in sys.argv[1:]:
        infer(bank, os.getenv("CAPILAR_661", "cpu"))
