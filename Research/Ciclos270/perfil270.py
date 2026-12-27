"""Combinar las cuatro familias sin reducir la incertidumbre que comparten."""

import numpy as np
from reloj255 import neural
from rutas270 import BUILD, T


def reduce(z, c, r):
    mean = c[..., 0].mean(1)
    sd = np.sqrt((c[..., 1] ** 2 + (c[..., 0] - mean[:, None]) ** 2).mean(1))
    within = c[..., 2].mean(1)
    return neural(z), mean, sd, within, r.mean(1)


def infer(x):
    from inferir270 import juntos

    return reduce(*juntos(x))


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    for label in ["dev", "validation"]:
        with np.load(BUILD / "ciclos258" / (label + ".npz")) as d:
            profile = d["profile"]
        out = []
        for i in range(0, len(profile), 600):
            out.append(infer(profile[i : i + 600]))
            print(label, i, flush=True)
        data = [np.concatenate(v) for v in zip(*out)]
        np.savez(
            T / (label + "270.tmp.npz"),
            **dict(zip(["net", "mean", "sigma", "prob", "risk"], data, strict=True)),
        )
        (T / (label + "270.tmp.npz")).replace(T / (label + "270.npz"))
