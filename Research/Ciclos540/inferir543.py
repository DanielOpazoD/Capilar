import json
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from train543 import Model, features
from rutas544 import HERE

torch.set_num_threads(3)


@lru_cache(None)
def load(i):
    f = HERE / f"nube/pesos/color{i}.npz"
    c = json.loads(f.with_suffix(".json").read_text())
    if (
        c["index"] != i
        or (c["arm"], c["fold"]) != divmod(i, 4)
        or c["sha256"] != sha256(f.read_bytes()).hexdigest()
    ):
        raise ValueError("Modelo inválido")
    model = Model()
    with np.load(f, allow_pickle=False) as z:
        model.load_state_dict({k: torch.from_numpy(z[k]) for k in z})
    return model.eval()


@torch.inference_mode()
def run(x):
    z = torch.from_numpy(np.ascontiguousarray(x, "f"))
    parts = []
    for j in range(4):
        a = features(z, j % 2)
        votes = []
        for i in range(j * 4, j * 4 + 4):
            y = torch.cat([load(i)(v) for v in a.split(64)])
            y[:, :, 2] += 1.25
            y[:, :, [0, 1, 3, 6]] = y[:, :, [0, 1, 3, 6]].sigmoid()
            votes.append(y[:, :, [0, 1, 2, 3, 6]].numpy())
        parts.append(np.mean(votes, axis=0))
    result = np.stack(parts, 1)
    if not np.isfinite(result).all():
        raise ValueError("Predicción inválida")
    return result


def predict(x):
    from color542 import reconstruct

    w = np.load(HERE / "Rojo542.npy")
    return np.concatenate(
        [
            run(np.concatenate([a, reconstruct(a, w)], 2))
            for a in np.array_split(x, 1 + len(x) // 128)
        ]
    )
