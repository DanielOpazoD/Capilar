"""Pares de desarrollo y ataques en perfiles. Ninguna etiqueta viaja al lector."""

import numpy as np
from rutas252 import A, T, BUILD, DEV, LAST, read

CUT = 22  # [0.50,5.75] seguido por 16 ventanas desde 6.00 hasta 9.75 s.


def development():
    from preparar251 import development as source

    path = T / "dev.npz"
    if not path.exists():
        np.savez(path, **source())
    d = np.load(path)
    f = dict(np.load(LAST / "ajuste.npz"))
    x = d["x"]
    t = d["t"]
    assert np.array_equal(t, f["target"]) and np.array_equal(d["date244"], f["t"])
    f.update(profile=x)
    pairs = []
    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as cells:
            idx = np.flatnonzero(f["g"] == k)
            pos = dict(zip(cells["keys"], idx))
            assert len(pos) == len(idx)
            from datos186 import transform

            assert np.array_equal(x[idx], transform(cells["x"]))
        for bank in ("deriva", "estres"):
            records = read(BUILD / f"ciclos{k - 5}" / bank / "registros.json")
            for a, b in zip(records[::2], records[1::2]):
                assert (
                    a["seed"] == b["seed"]
                    and a["slot"] + 1 == b["slot"]
                    and b["T"] is None
                )
                i, j = pos.get(a["key"]), pos.get(b["key"])
                if i is not None and j is not None and 6 <= t[i] < 8:
                    assert abs(t[i] - a["T"]) < 1e-5 and not np.isfinite(t[j])
                    pairs.append([i, j, a["seed"]])
    return f, np.array(pairs)


def twins(x, pairs, strength=1, swap=False, step=0):
    """Mismo prefijo observado por par. Modifica solo su cola después del corte."""
    i, j = pairs[:, :2].T
    a, b = x[i].copy(), x[j].copy()
    a[:, :CUT] = b[:, :CUT] = x[np.where(pairs[:, 2] % 2 == 1, i, j), :CUT]
    u, v = a[:, CUT:], b[:, CUT:]
    if strength != 1:
        center = (u + v) * 0.5
        dx = (u - v) * (0.5 * strength)
        u[:], v[:] = center + dx, center - dx
    if step > 0:
        # Cuantizar solo canales RGB de las medias, respetar la máscara de calidad.
        channels = np.r_[
            0:3, 7:10, [14 + 4 * k + j for k in range(13) for j in range(3)]
        ]
        for z in (u, v):
            z[:, :, channels] = np.rint(z[:, :, channels] / step) * step
    assert np.array_equal(a[:, :CUT], b[:, :CUT])
    return (b, a) if swap else (a, b)
