"""Simulador de pares. El control de bifurcación comparte toda la evolución inicial."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import paneles558

from lotes564 import TEST, WORK as ROOT, fork

paneles558.BANK.update(TEST)
paneles558.WORK = ROOT
from banco558 import SEEDS, WORK, b, bank, design, group  # noqa: E402


def scene(s):
    p = design(s)
    if group == "bifurca":
        rng = np.random.default_rng([564, s])
        p.update(
            goal=fork(s) + int(rng.integers(20, 43)) / 30,
            limit=round(float(rng.uniform(0.89, 0.899)), 5),
        )
        p["goal"] = round(30 * p["goal"]) / 30
    return p


def branches(h, r, t):
    if r["family"] == "nula" or not r["ceiling"]:
        return b.previous(h, r, t)
    # Limitar solo el tiempo transcurrido después de la bifurcación. Nada de
    # interpolación hasta el instante de separación, ni siquiera en la periferia.
    at = fork(r["hand"])
    base = dict(r, ceiling=0, goal=r["virtual"], case="lento", mode="completa")
    z, ix, w, d, _ = b.previous(h, base, t)
    end = np.interp(1 - r["ceiling"], 1 - d, t)
    assert end > at
    k = 1 / (end - at)
    u = np.maximum(t - at, 0)
    v = at + (end - at) * np.expm1(-k * u) / np.expm1(-k * u[-1])
    use = t > at
    for j in range(z.shape[1]):
        z[use, j] = np.interp(v[use], t, z[:, j])
    residual = z @ np.bincount(ix, weights=w, minlength=13)
    assert abs(residual[-1] - r["ceiling"]) < 1e-8
    return z, ix, w, residual, r["goal"]


if group == "bifurca":
    bank.design = scene
    bank.curve = branches
if __name__ == "__main__":
    if sys.argv[1] == "render":
        bank.main()
    elif sys.argv[1] == "masks":
        from propiedad555 import reference

        (WORK / "masks").mkdir(exist_ok=True)
        with ProcessPoolExecutor(
            int(os.getenv("MASKS", "3")), initializer=bank.renderer
        ) as pool:
            for s in pool.map(reference, SEEDS):
                print(s, flush=True)
