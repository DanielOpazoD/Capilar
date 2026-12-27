"""Conservar los cuatro niveles de supervisión en la inferencia de una toma."""

import numpy as np
from rutas282 import T, BUILD
from perfil270 import reduce


def infer(x):
    from inferir282 import completa

    z, c, r, h = completa(x)
    net, mean, sd, p, risk = reduce(z, c, r)
    # Dos réplicas por familia. Se contrastan solo señales de la misma película.
    families = c[:, :, :, 0].transpose(0, 2, 1)
    return dict(
        net=net,
        mean=mean,
        sigma=sd,
        prob=p,
        risk=risk,
        track=h.mean(1),
        families=families,
    )


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    with np.load(BUILD / "ciclos258/dev.npz") as d:
        x = d["profile"]
    blocks = []
    for j in range(0, len(x), 480):
        blocks.append(infer(x[j : j + 480]))
        print(j, flush=True)
    np.savez(
        T / "dev282.tmp.npz",
        **{k: np.concatenate([d[k] for d in blocks]) for k in blocks[0]},
    )
    (T / "dev282.tmp.npz").replace(T / "dev282.npz")
