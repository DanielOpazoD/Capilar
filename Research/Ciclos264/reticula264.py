"""Construcción ciega de las entradas del lector. Ninguna etiqueta dentro de los perfiles."""

import numpy as np
from rutas264 import A, T, LAST, DEV, BUILD, read
from preparar263 import ARCHIVE as OLD, TRIAL as PAST, EXTRA as FORMER
from datos240 import assemble

ARCHIVE = OLD + PAST + [FORMER]
TRIAL = ["J173", "Jderiva", "Jestres"]
EXTRA = "Kestres"
TRAIN = (125, 131, 137)
GRID = BUILD / "ciclos240/reticula"


def matrix(name):
    if name in PAST + [FORMER]:
        return LAST / "entradas"
    if name in OLD:
        return BUILD / "ciclos252/entradas"
    if name in TRIAL + [EXTRA]:
        return T / "entradas"
    raise ValueError(name)


def save(label, paths, target, start=None):
    dest = T / "raw"
    dest.mkdir(exist_ok=True)
    tmp = dest / (label + ".tmp.npy")
    buf = np.lib.format.open_memmap(
        tmp, mode="w+", shape=(len(paths), 39, 150, 4), dtype=np.float16
    )
    n = 0
    for part in assemble(paths, target, start):
        buf[n : n + len(part)] = part
        n += len(part)
    assert n == len(paths)
    buf.flush()
    tmp.replace(dest / (label + ".npy"))
    print(label, n, flush=True)


def cache(name):
    previous = GRID / (name + ".npy")
    if previous.exists():
        return previous
    path = T / "raw" / (name + ".npy")
    if path.exists():
        return path
    paths = []
    if name in ["train", "validation"]:
        groups = TRAIN if name == "train" else (143,)
        for k in groups:
            lookup = {}
            for label in (str(k), "deriva", "estres"):
                folder = BUILD / f"ciclos{k - 5}" / label
                lookup.update(
                    {
                        r["key"]: folder / "raw" / (r["key"] + ".npz")
                        for r in read(folder / "registros.json")
                        if r["idx"] is not None
                    }
                )
            with np.load(A / f"celdas{k}.npz") as data:
                paths.extend([lookup[key] for key in data["keys"]])
        save(name, paths, np.load(LAST / (name + ".npz"))["profile"])
    else:
        assert name in ARCHIVE
        src = matrix(name)
        meta = read(src / (name + ".json"))
        owner = {"Q": 258, "U": 258, "Y": 252, "V": 252, "X": 246, "Z": 246}[name[0]]
        folder = BUILD / f"ciclos{owner}"
        if name[0] in "UVZ":
            folder = folder / "confirmacion"
        for r in sorted(
            (r for r in meta if r["index"] is not None), key=lambda r: r["index"]
        ):
            assert len(paths) == r["index"]
            paths.append(folder / "banco" / r["bank"] / "raw" / (r["key"] + ".npz"))
        with np.load(src / (name + ".npz")) as a:
            save(name, paths, a["profile"], a["start"])
    return path


def raw(name):
    return np.load(cache(name), mmap_mode="r")


def labels(name):
    groups = {"train": TRAIN, "validation": (143,), "dev": DEV}[name]
    result = []
    for k in groups:
        lookup = {}
        for label in (str(k), "deriva", "estres"):
            with np.load(BUILD / f"ciclos{k - 5}" / "luz" / (label + ".npz")) as f:
                lookup.update(zip(f["keys"], f["canonical"]))
        with np.load(A / f"celdas{k}.npz") as f:
            result.extend([lookup[key] for key in f["keys"]])
    y = np.stack(result)
    assert y.ndim == 2 and y.shape[1] == 38 and np.isfinite(y).all()
    return y


if __name__ == "__main__":
    for k in ("train", "validation", "dev"):
        x = raw(k)
        y = labels(k)
        assert len(x) == len(y)
        print("Verificada", k, len(x), flush=True)
    for k in ARCHIVE:
        cache(k)
