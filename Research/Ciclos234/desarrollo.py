"""Observaciones de desarrollo reproducibles. No leer el examen."""

import numpy as np
from rutas234 import LAST, EARLIER, T, DEV, A
from regla232 import rescue, date, policy
from incertidumbre204 import truth
from persistencia234 import physical


def inputs():
    d = dict(np.load(EARLIER / "dev.npz"))
    a = dict(np.load(LAST / "ajuste.npz"))
    assert np.array_equal(a["t"], d["t"]) and np.array_equal(a["t2"], d["t2"])
    u = a["cv"]
    r = policy()[2]
    obs = dict(
        x=d["x"],
        s=d["s"],
        z=d["z"],
        clocks=d["clocks"],
        t2=d["t2"],
        base=date(a, u, r),
        c=d["c"],
        h=a["h"],
        admitted=a["c"] | rescue(a, u, r),
        u=u,
    )
    labs = []
    for k in DEV:
        seeds, y = truth(k)
        with np.load(A / f"celdas{k}.npz") as f:
            target = d["t"][d["g"] == k]
            assert np.array_equal(f["seed"], seeds)
            pos = f["y"][:, 0] > 0
            assert np.array_equal(pos, np.isfinite(target))
            np.testing.assert_allclose(f["y"][pos, 1], target[pos], atol=0.001)
        labs.append(y)
    return obs, d["t"], d["g"], np.concatenate(labs)


if __name__ == "__main__":
    obs, t, g, y = inputs()
    assert np.all(~np.isfinite(t[y[:, 0] > 0]))
    print("Campañas", len(t), np.isfinite(t).sum(), y[:, 0].sum())
    parts = [
        physical(obs["x"][ix], obs["base"][ix])
        for ix in np.array_split(np.arange(len(t)), 8)
    ]
    stage, valid, raw = [np.concatenate(r) for r in zip(*parts)]
    np.savez(
        T / "desarrollo.npz", **obs, t=t, g=g, y=y, stage=stage, valid=valid, raw=raw
    )
