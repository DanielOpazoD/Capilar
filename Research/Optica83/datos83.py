"""Reconstruir el comparador 82B en el mismo perfil que recibe el reloj candidato."""

import json
from functools import lru_cache
from unittest.mock import patch
import numpy as np
import torch
import datos82
from inferir82 import load, predict
from selector82 import votes, weights
from politica82 import decide, policy
from replica.correccion import corrected
from banco83 import HOME


@lru_cache
def models():
    return load()


def prepare(rr, x, z, old, phys):
    net = predict(models(), x)
    v = votes(z, old, phys, net, weights())
    for r in rr:
        i = r["idx"]
        a = v[i] if i is not None else None
        e, _ = decide(r["base"], r["onset"], a, policy())
        r["base"] = corrected(e, r["onset"], net[i] if i is not None else None, a)
    return rr, x, v


def clips(groups, root=HOME):
    with patch.object(datos82, "HOME", root):
        rr, full = datos82.raw(groups)
    return prepare(rr, *datos82.from_video(rr, full))


def development():
    out = []
    xs = []
    vs = []
    for tag in ("dev82", "test82", "extra"):
        if tag == "extra":
            rr, x, v = clips(
                {
                    "desafio": range(3700001, 3700025),
                    "replica82": range(3710001, 3710097),
                },
                datos82.HOME,
            )
        else:
            rows, *arr = datos82.get(tag)
            rr = [
                r
                for r in rows
                if r["idx"] is not None
                and (r["seed"] < 3680000 or r["seed"] // 1000 == 3691)
            ]
            ids = [r["idx"] for r in rr]
            for i, r in enumerate(rr):
                r["idx"] = i
            rr, x, v = prepare(rr, *(a[ids] for a in arr))
        print(tag, len(rr), len(x), flush=True)
        for r in rr:
            if r["idx"] is None:
                continue
            i = r["idx"]
            xs.append(x[i])
            vs.append(v[i])
            r["idx"] = len(out)
            out.append(r)
    assert len({r["key"] for r in out}) == len(out)
    (HOME / "dev.json").write_text(json.dumps(out, allow_nan=False))
    np.savez(HOME / "dev.npz", x=np.stack(xs), v=np.stack(vs))


if __name__ == "__main__":
    torch.set_num_threads(3)
    development()
