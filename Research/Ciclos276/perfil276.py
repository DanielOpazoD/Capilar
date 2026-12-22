"""El marcador de prefijo no sustituye el veredicto retrospectivo."""

from perfil270 import reduce
from rutas276 import T, BUILD
import numpy as np


def infer(profiles):
    from inferir276 import completa

    z, c, r, h = completa(profiles)
    # Combinar los marcadores con realimentación a la red y los de control.
    return (*reduce(z, c, r), h.mean(1))


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    for label in ["dev", "validation"]:
        with np.load(BUILD / "ciclos258" / (label + ".npz")) as d:
            x = d["profile"]
        blocks = []
        for i in range(0, len(x), 500):
            blocks.append(infer(x[i : i + 500]))
            print(label, i, flush=True)
        data = [np.concatenate(a) for a in zip(*blocks, strict=True)]
        np.savez(
            T / (label + "276.tmp.npz"),
            **dict(
                zip(
                    ["net", "mean", "sigma", "prob", "risk", "track"], data, strict=True
                )
            ),
        )
        (T / (label + "276.tmp.npz")).replace(T / (label + "276.npz"))
