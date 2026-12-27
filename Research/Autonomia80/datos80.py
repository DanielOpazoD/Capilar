import json

import numpy as np
import torch

from capas80 import appearance
from inferir80 import HOME, device, load, predict


def old():
    labels = []
    tensors = []
    for name in ("dev", "cal"):
        for r in json.loads((HOME / (name + ".json")).read_text()):
            with np.load(HOME / "cal" / (r["key"] + ".npz")) as z:
                if not z["x"].size:
                    continue
                t = float(r["T"] or 0.0)
                labels.append(
                    [float(r["seed"]), float(r["start"]), float(z["start"]), t]
                )
                tensors.append(z["x"])
    return np.asarray(labels), np.stack(tensors)


def initial():
    y, x = old()
    assert np.all((y[:, 0] >= 3600001) & (y[:, 0] < 3630000))
    np.savez(HOME / "base.npz", x=x, y=y, f=appearance(x))
    print("desarrollo", len(x), flush=True)


def run():
    nets = load(device())
    with np.load(HOME / "base.npz") as data:
        x = data["x"]
        p = predict(nets, x)
        np.savez(HOME / "salida.npz", p=p, f=data["f"], y=data["y"])


if __name__ == "__main__":
    import sys

    torch.set_num_threads(4)
    if "--inicial" in sys.argv:
        initial()
    else:
        run()
