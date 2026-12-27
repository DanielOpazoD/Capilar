"""Campañas previas de desarrollo con las mismas variables que verá el lector."""

import numpy as np
import torch
from rutas222 import T, PRIOR, LAST, DEV, A, read
from datos186 import transform
from ajustar214 import build
from fusion214 import predict as p214
from rescate217 import predict as p220


def prepare():
    x = []
    pred = []
    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as f, np.load(LAST / f"pred{k}.npz") as h:
            assert f["keys"].tolist() == h["keys"].tolist()
            x.append(transform(f["x"]))
            pred.append(h["z"])
    x = np.concatenate(x)
    pred = np.concatenate(pred)
    d, t, g = build()
    b, when, s, _ = p214(d, read(PRIOR.parent / "Ciclos210/Politica.json"))
    c, t2, z, score = p220(x, pred, b, when, s, d["dates"])
    return dict(x=x, b=b, c=c, t=t, g=g, when=when, t2=t2, s=s, z=z, clocks=d["dates"])


if __name__ == "__main__":
    from inferir223 import infer

    torch.set_num_threads(1)
    data = prepare()
    print("perfiles", len(data["t"]), flush=True)
    blocks = []
    for block in np.array_split(data["x"], 8):
        blocks.append(infer(block))
        print(len(blocks), flush=True)
    np.savez(T / "dev.npz", **data, net=np.concatenate(blocks))
