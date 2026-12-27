"""Mismas entradas de 244. La caché nunca recibe tiempo real, semillas o una identificación del desenlace."""

import hashlib
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
import archivo305 as previous
from regla250 import allowed, measures
from senales308 import ROOT, CACHE, evidence

NEW = previous.NEW
RECENT = [s + "305" for s in NEW]
OLD = previous.OLD + RECENT
DEST = CACHE / "resultados"


def inputs_for(k):
    if k in RECENT:
        return previous.inputs_for(k.removesuffix("305"))
    if k in previous.OLD:
        return previous.inputs_for(k)
    if k not in NEW:
        raise ValueError(k)
    path = CACHE / "lectura" / k / "entradas/Aestres.npz"
    video = np.load(path.parents[1] / "raw/Aestres.npy", mmap_mode="r")
    with np.load(path, allow_pickle=False) as f:
        a = {
            key: f[key]
            for key in f.files
            if key not in ("target", "g", "stable", "negativeStop")
        }
    return a, video, path


def selected(a):
    return allowed(a, measures(a), 1.0) | a["admitted"].astype(bool)


@lru_cache(None)
def version():
    h = hashlib.sha256()
    for name in (
        "train306.py",
        "residuo307.py",
        "senales308.py",
        "archivo311.py",
        "../Ciclos246/regla250.py",
        *[f"nube/pesos/color{i}.npz" for i in range(8)],
    ):
        h.update((ROOT / name).read_bytes())
    return h.digest()


def cached(k, a, raw):
    if k not in OLD:
        raise ValueError(k)
    path = CACHE / "ciego" / (k + ".npz")
    path.parent.mkdir(exist_ok=True)
    mask = selected(a)
    h = hashlib.sha256(version())
    for z in [a["profile"], raw, mask]:
        h.update(str((z.shape, z.dtype)).encode())
        h.update(np.ascontiguousarray(z))
    if path.exists():
        with np.load(path, allow_pickle=False) as f:
            if str(f["digest"]) == h.hexdigest():
                return {k: f[k] for k in f.files if k != "digest"}
    values = evidence(a["profile"], raw, mask)
    temp = path.with_suffix(".tmp.npz")
    np.savez(temp, digest=h.hexdigest(), **values)
    temp.replace(path)
    return values


def run(k):
    a, video, _ = inputs_for(k)
    cached(k, a, video)
    return k, len(video)


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as pool:
        for name, n in pool.map(run, OLD):
            print(name, n, flush=True)
