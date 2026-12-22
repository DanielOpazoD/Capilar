"""Perfiles emparejados exclusivamente para entrenar y estudiar representaciones."""

import numpy as np
from rutas258 import A, BUILD, LAST, DEV, T, read
from rutas252 import LAST as C246

TRAIN = (125, 131, 137)


def load_profiles(groups):
    from datos186 import transform

    x = []
    t = []
    g = []
    arms = []
    idx = []
    seeds = []
    count = 0
    for k in groups:
        with np.load(A / f"celdas{k}.npz") as a:
            x.append(transform(a["x"]))
            y = a["y"]
            t.append(np.where(y[:, 0] > 0, y[:, 1], np.inf))
            g.extend([k] * len(y))
            lookup = {key: count + i for i, key in enumerate(a["keys"])}
            seeds.extend(a["seed"])
            count += len(y)
        rows = read(BUILD / f"ciclos{k - 5}" / "estres" / "reto.json")
        for start in range(0, len(rows), 8):
            h = rows[start : start + 8]
            assert [r["arm90"] for r in h] == [
                v for v in ("limpio", "luz", "movimiento", "ambos") for _ in range(2)
            ]
            assert (
                len({r["seed"] for r in h}) == 1 and len({r["T"] for r in h[::2]}) == 1
            )
            assert all(r["T"] is None for r in h[1::2])
            ids = [lookup.get(r["key"], -1) for r in h]
            if min(ids) >= 0:
                arms.append(ids)
                idx.append([k, h[0]["seed"]])
    return dict(
        profile=np.concatenate(x),
        target=np.concatenate(t),
        campaign=np.array(g),
        seed=np.array(seeds),
        pairs=np.array(arms),
        group=np.array(idx),
    )


def development():
    a = dict(np.load(C246 / "ajuste.npz"))
    d = np.load(LAST / "dev.npz")
    a.update(profile=d["x"], color=d["color"], aux=d["aux"])
    assert np.array_equal(a["t"], d["date244"])
    return a


if __name__ == "__main__":
    seen = set()
    for name, groups in (("train", TRAIN), ("validation", [143]), ("dev", DEV)):
        data = load_profiles(groups)
        assert not (seen & set(data["seed"]))
        seen.update(data["seed"])
        if name == "dev":
            x = development()
            np.testing.assert_array_equal(x["profile"], data["profile"])
            np.testing.assert_allclose(x["target"], data["target"], atol=1e-5)
        np.savez(T / (name + ".npz"), **data)
        print(name, len(data["target"]), len(data["pairs"]), flush=True)
