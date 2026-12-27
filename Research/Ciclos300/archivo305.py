"""Precalcular solo señales ciegas de las 54 series históricas verificando los contenidos."""

import hashlib
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
from reticula282 import ARCHIVE, EXTRA, TRIAL, matrix, raw
from rutas282 import BUILD
from senales301 import CACHE, ROOT, evidence

NEW = ("examen", "confirmacion", "frontera")
PREVIOUS = ("examen293", "confirmacion293")
PRIOR = ("examen299", "confirmacion299", "frontera299")
OLD = ARCHIVE + TRIAL + [EXTRA] + list(PREVIOUS) + list(PRIOR)
DEST = BUILD / "ciclos300/resultados"


def inputs_for(k):
    if k in NEW or k in PREVIOUS or k in PRIOR:
        prev = k in PREVIOUS
        home = (
            BUILD
            / ("ciclos288" if prev else "ciclos294" if k in PRIOR else "ciclos300")
            / "lectura"
            / k.removesuffix("293").removesuffix("299")
        )
        path = home / "entradas/Aestres.npz"
        video = np.load(home / "raw/Aestres.npy", mmap_mode="r")
    else:
        assert k in OLD
        path = matrix(k) / (k + ".npz")
        video = raw(k)
    with np.load(path, allow_pickle=False) as f:
        a = {
            key: f[key]
            for key in f.files
            if key not in ("target", "g", "negativeStop", "stable")
        }
    return a, video, path


@lru_cache(None)
def version():
    h = hashlib.sha256()
    for name in [
        "train300.py",
        "senales301.py",
        "../Ciclos294/luz295.py",
        "../Ciclos288/espacio288.py",
        *[f"nube/pesos/color{i}.npz" for i in range(8)],
    ]:
        h.update((ROOT / name).read_bytes())
    return h.digest()


def signature(profile, video):
    h = hashlib.sha256(version())
    for z in (profile, video):
        h.update(str((z.dtype, z.shape)).encode())
        h.update(np.ascontiguousarray(z))
    return h.hexdigest()


def cached(k, a, video):
    if k not in OLD:
        raise ValueError(k)
    dest = CACHE / "ciego" / (k + ".npz")
    dest.parent.mkdir(exist_ok=True)
    digest = signature(a["profile"], video)
    if dest.exists():
        with np.load(dest, allow_pickle=False) as z:
            if str(z["digest"]) == digest:
                return {key: z[key] for key in z.files if key != "digest"}
    e = evidence(a["profile"], video)
    tmp = dest.with_suffix(".tmp.npz")
    np.savez(tmp, digest=digest, **e)
    tmp.replace(dest)
    return e


def run(k):
    a, video, _ = inputs_for(k)
    e = cached(k, a, video)
    return k, len(e["date"])


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        for k, n in pool.map(run, OLD):
            print(k, n, flush=True)
