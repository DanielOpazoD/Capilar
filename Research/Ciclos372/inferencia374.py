"""La misma entrada da una predicción sin acceso a otros videos."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from politica369 import predict
from revision370 import refine

from luz373 import infer
from matrices372 import sha, tensor
from train372 import Joint

HERE = Path(__file__).resolve().parent
PARAMS = HERE / "nube/pesos"


@lru_cache(maxsize=8)
def load(i):
    model = Joint(i >= 4)
    path = PARAMS / f"color{i}.npz"
    card = json.loads(path.with_suffix(".json").read_text())
    if card["sha256"] != sha(path) or card["index"] != i or card["multi"] != (i >= 4):
        raise ValueError("Pesos de otra ejecución")
    with np.load(path, allow_pickle=False) as weights:
        model.load_state_dict({k: torch.from_numpy(v) for k, v in weights.items()})
    return model.eval()


@torch.no_grad()
def singles(x):
    pred = []
    for i in range(8):
        model = load(i)
        d, event, late, logits = model(x)
        prob = logits.softmax(1)
        t = prob @ model.bins
        pred.append(
            torch.cat([torch.stack((t, event, late, prob[:, 30:].sum(1)), 1), d], 1)
        )
    return torch.stack(pred).numpy().astype("d")


def batch(inputs):
    x = torch.from_numpy(tensor(inputs))
    scores = np.concatenate([singles(xx) for xx in x.split(128)], axis=1)
    if not np.isfinite(scores).all():
        raise ValueError("Salida no finita")
    light = infer(inputs)
    out = []
    for j in range(len(x)):
        f = {k: float(v[j]) for k, v in light.items()}
        for key, arr in [
            ("central", scores[:4, j]),
            ("multi", scores[4:, j]),
            ("mix", scores[:, j]),
        ]:
            t, ev, late, p8, *d = arr.mean(0).tolist()
            f[key] = {
                "t": t,
                "ev": ev,
                "late": late,
                "p8": p8,
                "sd": float(arr[:, 0].std()),
                "minEv": float(arr[:, 1].min()),
                "d8": d[30],
                "end": sum(d[-2:]) / 2,
                "d": d,
            }
        out.append(f)
    return out


def legacy(r):
    old, e, reason = predict(r["old"], r["m"], r["p"], r["simple"], r["pares"])
    old["revisada"], rev = refine(old, e if r["m"]["valid"] else {})
    return old, e, reason, rev
