"""Todos los relojes se calculan sobre prefijos observados de una sola toma."""

from functools import lru_cache
from hashlib import sha256
import json
import numpy as np
import torch
from train531 import Model
from rutas532 import HERE

torch.set_num_threads(1)


@lru_cache(None)
def load(i):
    f = HERE / f"nube/pesos/color{i}.npz"
    card = json.loads(f.with_suffix(".json").read_text())
    if (
        card["index"] != i
        or (card["arm"], card["fold"]) != divmod(i, 4)
        or sha256(f.read_bytes()).hexdigest() != card["sha256"]
    ):
        raise ValueError("Modelo alterado")
    m = Model(i // 4)
    with np.load(f, allow_pickle=False) as z:
        m.load_state_dict({k: torch.from_numpy(z[k]) for k in z})
    return m.eval()


@torch.inference_mode()
def predict(x):
    z = torch.from_numpy(np.ascontiguousarray(x, dtype="f"))
    outputs = []
    for i in range(16):
        p = torch.cat([load(i)(chunk)[0] for chunk in z.split(100)])
        p[:, :, [0, 1, 3]] = p[:, :, [0, 1, 3]].sigmoid()
        p[:, :, 2] = 1 + 0.35 * p[:, :, 2]
        outputs.append(p.numpy())
    v = np.stack(outputs, 1).reshape(len(x), 4, 4, 19, 4)
    if not np.isfinite(v).all():
        raise ValueError("Predicción inválida")
    return v.mean(2)
