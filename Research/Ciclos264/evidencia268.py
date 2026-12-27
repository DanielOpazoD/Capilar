"""Evidencia de cruce separada de la datación. Nunca lee grupos ni desenlaces."""

from functools import lru_cache
import numpy as np
from rutas264 import ROOT, read
from lector262 import predict
from lector256 import settings as previous
from reloj255 import neural, design, apply
from regla256 import decide as old
from contrafactual254 import evidence as tail
from zonas266 import predict as colors
from cola266 import outputs
from reloj268 import adjust


def legacy(a):
    from inferir252 import detalle as former
    from inferir258 import detalle

    m, tree, rule, _ = previous()
    prior = neural(former(a["profile"]))
    center, features = design(a, prior)
    base, when, _, _ = old(
        a, tail(a["profile"], m), prior, apply(features, tree), center, rule
    )
    z = neural(detalle(a["profile"]))
    d, q, ok, date, *_ = predict(a, prior, z)
    return dict(a, from256=base, from262=ok, agree=base & ok, proposed=date), when, d, q


def nets(x):
    from inferir265 import juntos

    z, check = juntos(x)
    return neural(z), check


@lru_cache(None)
def settings():
    return (
        dict(np.load(ROOT / "Optica266.npz")),
        read(ROOT / "Cola266.json"),
        dict(np.load(ROOT / "Reloj268.npz")),
        read(ROOT / "Regla268.json"),
    )


def evidence(a, raw):
    opt, tail, clock, rule = settings()
    obs = colors(raw, opt)
    c = outputs(obs, tail)
    dt = adjust(a, obs, clock)
    z, check = nets(a["profile"])
    return z, check, c, dt, rule


if __name__ == "__main__":
    from rutas264 import T, LAST
    import torch

    torch.set_num_threads(1)
    with np.load(LAST / "dev.npz") as d:
        print(d.files, flush=True)
        x = d["profile"] if "profile" in d else d["x"]
    z, v = nets(x)
    np.savez(T / "dev265.tmp.npz", z=z, v=v)
    (T / "dev265.tmp.npz").replace(T / "dev265.npz")
    print(z.shape, v.shape, flush=True)
