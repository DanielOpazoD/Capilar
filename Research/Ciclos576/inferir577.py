"""Los predictores por toma reciben medidas, sin referencias de los casos vecinos."""

import json
import sys
from functools import lru_cache
from hashlib import sha256

import numpy as np
import torch
from torch.nn.functional import softplus

from observacion576 import HERE, WORK
from train577 import Model, features

torch.set_num_threads(3)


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
        and meta["model"] == digest(HERE / "train577.py")
        and meta["input"] == json.loads((root / "matrices.json").read_text())["input"]
        and meta["program"] == digest(root / "entrenar577.py")
    ):
        raise ValueError("Fallo en el recibo de la red")
    net = Model(i // 4)
    with np.load(path, allow_pickle=False) as w:
        net.load_state_dict({k: torch.from_numpy(v) for k, v in w.items()})
    return net.eval()


@torch.inference_mode()
def predict(x, arm):
    n = 101 if arm % 2 else 81
    data = torch.as_tensor(x[:, :n], dtype=torch.float32)
    out = []
    if data.shape[1] != n:
        raise ValueError("No hay suficientes cuadros")
    for group in data.split(128):
        obs = features(group, arm)
        estimates = []
        for i in range(arm * 4, arm * 4 + 4):
            f, p = load(i)(obs)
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


def predict_pair(x, tail=False):
    i = int(tail)
    return np.concatenate([predict(x, i), predict(x, 2 + i)], axis=1)


def main(names, prior):
    for name in names:
        with np.load(WORK / f"{name}_x.npz") as f:
            short = f["x"]
            if not prior:
                longer = f["largo"]
        if prior:
            from inferir573 import infer

            result = infer(short)
            np.save(WORK / f"{name}_574.npy", result)
            print("574", name, len(short), flush=True)
        else:
            for arm in (0, 2, 1, 3):
                result = predict(longer if arm % 2 else short, arm)
                np.save(WORK / f"{name}_577_{arm}.npy", result)
                print(name, arm, len(short), flush=True)


if __name__ == "__main__":
    main(sys.argv[2:], sys.argv[1] == "574")
