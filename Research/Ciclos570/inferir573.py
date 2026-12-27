"""Inferencia local para el laboratorio. Un archivo aislado, sin contexto de otros pacientes."""

import json
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch.nn.functional import softplus
from observacion570 import HERE
from train572 import Model, features as inputs

torch.set_num_threads(3)
ARMS = ("centro", "anillo", "textura", "inercial")


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


@lru_cache(None)
def load(i):
    root = HERE / "nube"
    path = root / "pesos" / f"color{i}.npz"
    meta = json.loads(path.with_suffix(".json").read_text())
    if not (
        meta["index"] == i
        and meta["arm"] == i // 4
        and meta["sha256"] == digest(path)
        and meta["model"] == digest(HERE / "train572.py")
        and meta["input"] == json.loads((root / "matrices.json").read_text())["input"]
        and meta["program"] == digest(root / "entrenar572.py")
    ):
        raise ValueError("Pesos o recibo incompatibles")
    net = Model()
    with np.load(path, allow_pickle=False) as weights:
        net.load_state_dict({k: torch.from_numpy(v) for k, v in weights.items()})
    return net.eval()


@torch.inference_mode()
def infer(x, arm=3):
    z = torch.as_tensor(x, dtype=torch.float32)
    out = []
    for group in z.split(128):
        obs = inputs(group, arm)
        estimates = []
        for i in range(4 * arm, 4 * arm + 4):
            f, level = load(i)(obs)
            estimates.append(
                torch.cat(
                    [
                        f[:, :8].softmax(1),
                        5 + f[:, 8:9],
                        softplus(f[:, 9:10]),
                        f[:, 10:11].sigmoid(),
                        level.sigmoid(),
                    ],
                    1,
                )
            )
        r = torch.stack(estimates)
        out.append(torch.cat([r.mean(0), r.std(0, unbiased=False)], 1).numpy())
    return np.concatenate(out).astype(float)


def stats(out):
    probability, time, error, event, final, sd = (
        out[:, 0],
        out[:, 8],
        out[:, 9],
        out[:, 10],
        out[:, 91],
        out[:, 100],
    )
    rank = np.sqrt(event * probability) - 0.18 * (sd + error)
    return rank, time, error, final, sd
