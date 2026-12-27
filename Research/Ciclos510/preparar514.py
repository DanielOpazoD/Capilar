"""Producir observaciones de un único video sin consultar la respuesta esperada."""

import sys
import numpy as np
from rutas514 import HERE, WORK
from evidencia495 import collect, hashes, write
from incertidumbre495 import load, predict
from politica496 import decide
from datos500 import feature

TAGS = ("desarrollo", "examen", "replica", "extra")


def prepare(tag):
    from observar490 import wait

    wait(WORK / f"lector{tag}.json")
    assert hashes() == load()["hashes"]
    rr = collect(tag, WORK)
    with np.load(WORK / f"signals{tag}.npz", allow_pickle=False) as z:
        xs = z["x"]
    mat = []
    for r, x in zip(rr, xs, strict=True):
        r["risk"] = predict(r)
        mat.append(feature(decide(r), x))
    np.save(WORK / f"entrada{tag}.npy", np.stack(mat))
    write(WORK / f"base{tag}.json", rr)
    print(tag, len(rr), "base", flush=True)


def neural(tag):
    from observar490 import wait
    from inferir500 import predict as forward

    wait(WORK / f"base{tag}.json")
    wait(HERE.parent / "Ciclos498/nube/Nube.json")
    mat = np.load(WORK / f"entrada{tag}.npy", allow_pickle=False)
    pred = forward(mat)
    write(WORK / f"red{tag}.json", pred)
    print(tag, len(pred), "red", flush=True)


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    for t in sys.argv[2:] or TAGS:
        {"base": prepare, "red": neural}[sys.argv[1]](t)
