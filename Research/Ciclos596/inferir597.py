"""Los predictores por toma reciben medidas, sin referencias de los casos vecinos."""

import json
import os
import sys
from functools import lru_cache
from hashlib import sha256

import numpy as np
import torch
from torch.nn.functional import softplus

from banco596 import HERE, WORK
from train597 import Model, features

DEVICE = os.environ.get("CAPILAR_597", "cpu")
torch.set_num_threads(1 if DEVICE == "mps" else 3)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


@lru_cache(None)
def load(i):
    root = HERE / "nube"
    path = root / "pesos" / f"color{i}.npz"
    meta = json.loads(path.with_suffix(".json").read_text())
    if not (
        meta["index"] == i
        and meta["arm"] == i // 4
        and meta["sha256"] == digest(path)
        and meta["model"] == digest(HERE / "train597.py")
        and meta["input"] == json.loads((root / "matrices.json").read_text())["input"]
        and meta["program"] == digest(root / "entrenar597.py")
    ):
        raise ValueError("Fallo en el recibo de la red")
    net = Model(i // 4)
    with np.load(path, allow_pickle=False) as w:
        net.load_state_dict({k: torch.from_numpy(v) for k, v in w.items()})
    return net.eval().to(DEVICE)


@torch.inference_mode()
def predict(x, arm):
    n = 101
    data = torch.as_tensor(x[:, :n], dtype=torch.float32)
    out = []
    if data.shape[1] != n:
        raise ValueError("No hay suficientes cuadros")
    for group in data.split(192):
        obs = features(group, arm).to(DEVICE)
        estimates = []
        rows = [load(i)(obs) for i in range(arm * 4, arm * 4 + 4)]
        for a, b, _ in rows:
            f, p = a.cpu(), b.cpu()
            estimates.append(
                torch.cat(
                    [
                        f[:, :8].softmax(1),
                        5 + f[:, 8:9],
                        softplus(f[:, 9:10]),
                        f[:, 10:11].sigmoid(),
                        p[:, 80:81].sigmoid(),
                        p[:, -1:].sigmoid(),
                    ],
                    1,
                )
            )
        out.append(torch.stack(estimates, 1).numpy())
    return np.concatenate(out).astype(float)


def ensembles(x):
    return np.stack([predict(x, i) for i in range(4)], axis=1)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        with np.load(WORK / f"{name}.npz") as f:
            x = f["x"]
        if name == "historico":
            keys = [sha256(a.tobytes()).hexdigest() for a in x]
            _, pick, inv = np.unique(keys, return_index=True, return_inverse=True)
            p = ensembles(x[pick])[inv]
        else:
            p = ensembles(x)
        assert np.isfinite(p).all() and p.shape == (len(x), 4, 4, 13)
        np.save(WORK / f"{name}_redes.npy", p)
        print(name, len(x), flush=True)
