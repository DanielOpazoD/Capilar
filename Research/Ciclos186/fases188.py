"""Ablación descriptiva del paso entre ventanas en campañas previas al examen."""

import numpy as np
import torch
from datos186 import W, ROOT, read, write, BUILD
from inferir189 import phase188
from comparar191 import scores


def history(k):
    with np.load(W / f"pred{k}.npz") as f:
        z = {key: q[2] for key, q in zip(f["keys"], f["z"], strict=True)}
    rr = [
        r
        for r in read(BUILD / f"ciclos{k - 5}/estres/registros.json")
        if r["idx"] is not None
    ]
    with np.load(W / f"ventanas/{k}.npz") as f:
        assert [r["key"] for r in rr] == f["keys"].tolist()
        mid = phase188(f["x"])
    for r, p in zip(rr, mid, strict=True):
        a = z[r["key"]]
        r.update(bank="estres", predictions=dict(original=a, doble=0.5 * (a + p)))
    return {key: scores(rr, key) for key in ["original", "doble"]}


if __name__ == "__main__":
    torch.set_num_threads(1)
    print("Perfil y reloj en el reto lento")
    out = {}
    for k in (149, 155, 161, 167):
        if (W / f"ventanas/{k}.npz").exists():
            out[k] = history(k)
            print(k, out[k], flush=True)
    write(ROOT / "Fases.json", out)
