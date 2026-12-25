"""Inferencia por prefijo. No emplea tiempo real, etiquetas del simulador ni identificadores."""

import json, sys
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from contacto546 import HERE, Z
from train550 import Model, permutation, features

torch.set_num_threads(3)


@lru_cache(None)
def load(index):
    f = HERE / f"nube/pesos/color{index}.npz"
    c = json.loads(f.with_suffix(".json").read_text())
    assert c["index"] == index and (c["arm"], c["fold"]) == divmod(index, 4)
    assert sha256(f.read_bytes()).hexdigest() == c["sha256"]
    assert sha256((HERE / "train550.py").read_bytes()).hexdigest() == c["model"]
    model = Model()
    with np.load(f, allow_pickle=False) as z:
        model.load_state_dict({k: torch.from_numpy(z[k]) for k in z})
    return model.eval()


@torch.inference_mode()
def predict(x):
    a = torch.as_tensor(x, dtype=torch.float32)
    parts = []
    for arm in range(4):
        votes = []
        for fold in range(4):
            if arm == 1 or fold == 0:
                mix = (
                    permutation(9 * ((len(a) + 8) // 9), 46000 + fold, "cpu")[: len(a)]
                    if arm == 1
                    else None
                )
                v = features(a, arm, mix)
            out = torch.cat([load(arm * 4 + fold)(u) for u in v.split(36)])
            out[:, :, [0, 1, 3, 4]] = out[:, :, [0, 1, 3, 4]].sigmoid()
            out[:, :, 2] += 1.25
            votes.append(out.numpy())
        parts.append(np.stack(votes, 1))
    result = np.stack(parts, 1)
    if not np.isfinite(result).all():
        raise ValueError("Lectura inválida")
    return result


def run(group):
    with np.load(Z / (group + ".npz")) as f:
        x = f["x"]
    parts = []
    # La permutación queda fija dentro de cada mano de nueve entradas.
    for i in range(0, len(x), 216):
        parts.append(predict(x[i : i + 216]))
        print(group, i, flush=True)
    np.save(Z / (group + "550.npy"), np.concatenate(parts))


if __name__ == "__main__":
    for g in sys.argv[1:]:
        run(g)
