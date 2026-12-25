"""Aplicar las redes sobre la secuencia ya recortada. Todas las convoluciones son causales."""

import json
from functools import lru_cache
from hashlib import sha256

import numpy as np
import torch

from campos552 import HERE
from train556 import Model, features


@lru_cache(None)
def weights(index):
    path = HERE / f"nube/pesos/color{index}.npz"
    card = json.loads(path.with_suffix(".json").read_text())
    assert card["index"] == index and (card["arm"], card["fold"]) == divmod(index, 4)
    assert sha256(path.read_bytes()).hexdigest() == card["sha256"]
    assert card["model"] == sha256((HERE / "train556.py").read_bytes()).hexdigest()
    model = Model()
    with np.load(path, allow_pickle=False) as params:
        model.load_state_dict({k: torch.from_numpy(params[k]) for k in params.files})
    return model.eval()


@torch.inference_mode()
def predict(z):
    torch.set_num_threads(2)
    x = features(torch.as_tensor(z, dtype=torch.float32))
    out = []
    for k in range(16):
        p = torch.cat([weights(k)(a) for a in x.split(128)])
        p[:, :, [0, 1, 3, 5]] = p[:, :, [0, 1, 3, 5]].sigmoid()
        p[:, :, 2] = p[:, :, 2].clamp(-2.5, 2.6).exp()
        out.append(p.numpy())
    res = np.stack(out, 1).reshape(len(z), 4, 4, z.shape[1], 16)
    assert np.isfinite(res).all()
    return res
