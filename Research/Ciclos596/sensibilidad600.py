"""Sensibilidad 600. Cambiar únicamente el tiempo de la contaminación del anillo."""

import inspect
import json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np

import dominio596
from banco596 import WORK, capture

START, COUNT = 6030000, 320


@lru_cache(maxsize=1)
def instrument():
    """Copia aislada del generador local congelado, sin reescribir su fichero."""
    source = inspect.getsource(dominio596.family)
    header = "def family(seed, shift=False):"
    original = """    if rng.random() < 0.24:
        ids = 13 + rng.choice(8, 3, replace=False)
        drive[:, :, ids] += full[:, ids] * patch[ids] * un(0.18, 0.36)"""
    # Conservar exactamente los sorteos posteriores de la cámara, incluso
    # cuando haya que añadir una contaminación que antes no existía.
    intervention = """    ring = rng if rng.random() < 0.24 else np.random.default_rng([600, seed, 603])
    ids = 13 + ring.choice(8, 3, replace=False)
    profile = full if alternate is None else missing(alternate)
    drive[:, :, ids] += profile[:, ids] * patch[ids] * ring.uniform(0.18, 0.36)"""
    if source.count(header) != 1 or source.count(original) != 1:
        raise ValueError("Cambió el modelo de cámara. Revisar la intervención.")
    source = source.replace(header, "def family(seed, alternate=None, shift=False):")
    scope = vars(dominio596).copy()
    # Solo la función local importada. El generador no admite código externo.
    exec(compile(source.replace(original, intervention), "<anillo600>", "exec"), scope)  # noqa: S102
    return scope["family"]


def pairs():
    seeds = np.arange(START, START + COUNT)
    rng = np.random.default_rng([600, 603])
    while True:
        # El generador escoge el intervalo de duración según la semilla módulo 8.
        # Asignar cinco donantes por cada par de intervalos, sin descartar curvas.
        matrix = np.stack([rng.permutation(seeds[j::8]) for j in range(8)])
        donors = np.empty_like(seeds)
        for i in range(8):
            donors[i::8] = rng.permutation(matrix[:, 5 * i : 5 * i + 5].ravel())
        table = np.bincount(8 * (seeds % 8) + donors % 8, minlength=64)
        assert np.all(table == 5)
        if np.all(seeds != donors):
            return list(zip(seeds.tolist(), donors.tolist(), strict=True))


def passive(fam):
    x, b = zip(*(capture(*row[3:6]) for row in fam), strict=True)
    return np.stack(x), np.stack(b)


def pair(arg):
    seed, donor = arg
    base = dominio596.family(seed)
    other = dominio596.family(donor)[0]
    forced = instrument()
    a = forced(seed)
    b = forced(seed, np.r_[np.zeros(20), other[2]][:, None])
    rows = []
    changed = np.zeros(21, bool)
    for i, (orig, aa, bb) in enumerate(zip(base, a, b, strict=True)):
        assert orig[:2] == aa[:2] == bb[:2]
        for case in (aa, bb):
            assert np.array_equal(orig[2], case[2])
            assert np.array_equal(orig[5], case[5], equal_nan=True)
            for j in (3, 4):
                assert np.array_equal(orig[j][:20], case[j][:20])
        changed |= np.any(aa[3] != bb[3], axis=(0, 2))
        rows.append(
            {
                "id": f"{seed}.{i}",
                "grupo": seed,
                "caso": aa[0],
                "verdad": float(aa[1]) if i == 0 else None,
            }
        )
    assert changed.sum() == 3 and not changed[:13].any()
    for orig, aa, bb in zip(base, a, b, strict=True):
        for case in (aa, bb):
            for j in (3, 4):
                assert np.array_equal(orig[j][:, ~changed], case[j][:, ~changed])
    return passive(a), passive(b), rows, other[1]


def generate():
    WORK.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        batch = list(pool.map(pair, pairs(), chunksize=4))
    a, b, meta, durations = zip(*batch, strict=True)
    rows = [r for fam in meta for r in fam]
    true = [fam[0]["verdad"] for fam in meta]
    assert sorted(true) == sorted(durations)
    assert len({r["id"] for r in rows}) == 8 * COUNT
    print(
        "Correlación T90 receptor y donante",
        np.corrcoef(true, durations)[0, 1],
        flush=True,
    )
    for name, cases in (("anillo", a), ("testigo", b)):
        x, prior = map(np.concatenate, zip(*cases, strict=True))
        assert x.shape == (COUNT * 8, 101, 32) and prior.shape == (COUNT * 8, 101, 60)
        assert np.isfinite(x).all() and np.isfinite(prior).all()
        tmp = WORK / f"{name}.tmp.npz"
        np.savez(tmp, x=x, prior=prior)
        (WORK / f"{name}.json").write_text(json.dumps(rows, allow_nan=False))
        tmp.replace(WORK / f"{name}.npz")
        print(
            name,
            len(rows),
            "prior no finito",
            np.count_nonzero(~np.isfinite(prior)),
            flush=True,
        )


if __name__ == "__main__":
    generate()
