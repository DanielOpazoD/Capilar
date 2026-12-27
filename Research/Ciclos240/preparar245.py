"""Materializar observaciones y comparadores congelados, sin ejecutar la política nueva."""

import numpy as np
from rutas240 import T, LAST, PRIOR, write, read
from preparar239 import standard, inputs, ARCHIVE, BANKS
from datos240 import pack, historical
from verde240 import profile
from sello238 import verify
from inferir236 import infer
from regla238 import predict
from consenso234 import consensus

OLD = [*ARCHIVE, *BANKS, "mas"]
NEW = ["E" + k for k in BANKS]


def prepare(name):
    new = name in NEW
    if new or name == "mas":
        extra = name == "mas"
        parts = [
            standard(k, LAST if extra else T, extra)
            for k in (("173", "estres") if extra else (name[1:],))
        ]
        meta, keys, rows, x, geom, start = zip(*parts)
        r = sum(rows, [])
        idx = {key: i for i, key in enumerate(sum(keys, []))}
        m = sum(meta, [])
        assert len(idx) == len(r)
        a = dict(
            **inputs(r),
            x=np.concatenate(x),
            geom=np.concatenate(geom),
            start=np.concatenate(start),
        )
        for s in m:
            i = idx.get(s["key"])
            s["index"] = i
            for k in ("220", "232"):
                s[k] = r[i][k] if i is not None else None
        paths = (
            [
                T / "banco" / s["bank"] / "raw" / (s["key"] + ".npz")
                for s in m
                if s["index"] is not None
            ]
            if new
            else historical(name, m)
        )
        pack(name, paths, a["x"], a["start"])
    else:
        a = dict(np.load(LAST / "base" / f"{name}.npz"))
        m = read(LAST / "base" / f"{name}.json")
    return m, a


def previous(a):
    sel, time, u, fixed, z = predict(a, infer(a["x"]))
    ok = a["geom"]
    selected = (a["admitted"] & ~a["c"]) | ((fixed.sum(1) >= 2) & (a["admitted"] | sel))
    return dict(
        choose=selected & ok,
        clock=np.where(a["admitted"], a["base"], time),
        select238=sel & ok,
        time238=time,
        tests=z,
        fixed=fixed & ok[:, None],
    )


def stage(name):
    verify()
    path = T / "entradas"
    path.mkdir(exist_ok=True)
    if (path / f"{name}.npz").exists():
        return
    rows, a = prepare(name)
    raw = np.load(T / "reticula" / f"{name}.npy", mmap_mode="r")
    verde = profile(raw, a["base"])
    prior = previous(a)
    if name in OLD:
        file = "Extra" if name == "mas" else ("N" if name in BANKS else "R") + name
        archive = read(PRIOR / (file + ".json"))
        original = {r["key"]: r for r in archive}
        assert len(rows) == len(original)
        for r in rows:
            orig = original[r["key"]]
            assert r["T"] == orig["T"]
            for k, p, time in [
                ("232", a["admitted"], a["base"]),
                ("238", prior["select238"], prior["time238"]),
                ("acuerdo", prior["choose"], prior["clock"]),
            ]:
                was = consensus(orig) if k == "acuerdo" else orig[k]
                i = r["index"]
                assert bool(was) == bool(i is not None and p[i]), (k, r["key"])
                if was:
                    assert abs(time[i] - was["t90"]) < 0.001
    write(path / f"{name}.json", rows)
    np.savez(
        path / f"{name}.npz",
        **a,
        **{"v_" + k: v for k, v in verde.items()},
        **{"p_" + k: v for k, v in prior.items()},
    )
    print(name, len(rows), len(raw), flush=True)


if __name__ == "__main__":
    import torch, sys

    torch.set_num_threads(1)
    for k in (
        (["mas"] + [l for l in OLD if l != "mas"])
        if sys.argv[1] == "archivo"
        else sys.argv[1:]
    ):
        stage(k)
