"""Cruzar perfiles con su retícula de 150 puntos. Comprobar orden, reloj y valores antes de emitir."""

import numpy as np
from rutas240 import T, LAST, DEV, A, BUILD, read, PRIOR
from datos186 import transform
from atlas181 import detail


def assemble(paths, target, start=None):
    assert len(paths) == len(target)
    out = T / "reticula"
    out.mkdir(exist_ok=True)
    for i in range(0, len(paths), 48):
        raw = []
        for j, p in enumerate(paths[i : i + 48], i):
            with np.load(p, allow_pickle=False) as f:
                raw.append(
                    f["x"] if "x" in f and f["x"].shape == (39, 150, 4) else f["raw"]
                )
                if start is not None:
                    v = f["start"] if "start" in f else f["onset"]
                    assert abs(float(v) - start[j]) < 1.0e-5
        a = np.stack(raw)
        assert np.isfinite(a).all() and a.shape[1:] == (39, 150, 4)
        np.testing.assert_allclose(
            transform(detail(a)), target[i : i + len(a)], atol=1e-5
        )
        yield a


def dev_paths():
    paths = []
    for k in DEV:
        keys = []
        for arm in [str(k), "deriva", "estres"]:
            folder = BUILD / f"ciclos{k - 5}" / arm
            for r in read(folder / "registros.json"):
                if r["idx"] is not None:
                    keys.append(r["key"])
                    paths.append(folder / "raw" / (r["key"] + ".npz"))
        with np.load(A / f"celdas{k}.npz") as f:
            assert keys == f["keys"].tolist()
    return paths


def historical(label, rows):
    paths = []
    for r in sorted(
        (r for r in rows if r["index"] is not None), key=lambda r: r["index"]
    ):
        assert r["index"] == len(paths)
        k = r["bank"]
        if label == "185" or label[:3].isdigit() and len(label) > 3:
            folder = (
                A / "contraste"
                if label == "185"
                else BUILD / f"ciclos{int(label[:3]) - 5}" / label[3:]
            ) / "registro"
        elif label in ("extra", "mas"):
            folder = (
                BUILD
                / ("ciclos228" if label == "extra" else "ciclos234")
                / "extra"
                / k
                / "raw"
            )
        else:
            folder = (
                (
                    BUILD / f"ciclos{int(label) - 5}"
                    if label.isdigit() and int(label) > 200
                    else LAST
                )
                / "banco"
                / k
                / "raw"
            )
        paths.append(folder / (r["key"] + ".npz"))
    return paths


def pack(name, paths, target, start=None):
    dest = T / "reticula"
    dest.mkdir(exist_ok=True)
    p = dest / (name + ".npy")
    if p.exists():
        assert len(np.load(p, mmap_mode="r")) == len(target)
        return
    tmp = p.with_suffix(".tmp.npy")
    z = np.lib.format.open_memmap(
        tmp, mode="w+", dtype=np.float16, shape=(len(paths), 39, 150, 4)
    )
    n = 0
    for a in assemble(paths, target, start):
        z[n : n + len(a)] = a
        n += len(a)
    assert n == len(paths)
    z.flush()
    tmp.replace(p)
    print(name, n, flush=True)


if __name__ == "__main__":
    import sys

    if sys.argv[1] == "dev":
        pack("dev", dev_paths(), np.load(LAST / "desarrollo.npz")["x"])
    else:
        for p in sorted((LAST / "base").glob("*.npz")):
            label = p.stem
            paths = historical(label, read(p.with_suffix(".json")))
            a = np.load(p)
            pack(label, paths, a["x"], a["start"])
