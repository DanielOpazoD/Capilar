"""Nuevas tomas independientes, cambios de contraste y pares con pausas antes de la cámara."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import banco544
import banco545
import numpy as np
import referencia540

B = Path(__file__).resolve().parents[2] / "build/ciclos552"
GROUP = os.environ["SERIE"]
SEEDS = {
    k: range(base, base + n)
    for k, base, n in [
        ("control", 31095001, 48),
        ("replica", 31096001, 48),
        ("lentos", 31097001, 32),
        ("pausa", 31098001, 24),
    ]
}
WORK = B / GROUP
bank = banco545.bank
bank.ROOT = WORK / "banco"
bank.GROUPS = referencia540.GROUPS = {"examen": SEEDS[GROUP]}
referencia540.WORK = WORK
referencia540.root = lambda s: bank.ROOT
previous = bank.curve
orig = banco544.design


def design(s):
    p = orig(s)
    rng = np.random.default_rng([555, s])
    if GROUP == "lentos":
        a, b = [
            (78, 118),
            (119, 154),
            (155, 179),
            (180, 199),
            (200, 219),
            (220, 234),
            (235, 240),
            (241, 255),
        ][p["cell"]]
        p["goal"] = int(rng.integers(a, b + 1)) / 30
    if GROUP == "pausa":
        p.update(
            goal=int(rng.integers(39, 161)) / 30,
            limit=round(float(rng.uniform(0.72, 0.899)), 5),
            contrast=round(float(rng.uniform(0.92, 2.85)), 4),
        )
    return p


def delayed(h, r, t):
    """Reprogramar la evolución local antes de renderizar. Los gemelos comparten el prefijo."""
    if r["family"] == "nula":
        return previous(h, r, t)
    goal = r["virtual"]
    lim = design(r["hand"])["limit"]
    complete = dict(r, ceiling=0.0)
    a, ix, w, d, _ = previous(h, complete, t)
    # Incluir el intervalo de retardo local. No cambiar la retirada ni el instante objetivo.
    cut = np.interp(lim, 1 - d, t)
    t1 = goal * 0.50
    t2 = t1 + min(goal * 0.33, 0.48 + (r["hand"] % 4) * 0.22)
    u = np.where(
        t <= 0,
        t,
        np.where(t < goal, np.interp(t, [0, t1, t2, goal], [0, cut, cut, goal]), t),
    )
    a, ix, w, d, _ = previous(h, complete, u)
    b, _, _, _, _ = previous(h, dict(r, ceiling=1 - lim), t)
    freeze = (t >= t1) & ((t <= t2) | bool(r["ceiling"]))
    a[freeze] = b[-1]
    wt = np.bincount(ix, weights=w, minlength=13)
    # La interpolación del tiempo de corte puede exceder la cota en el último cuadro.
    a[t < t1] = np.maximum(a[t < t1], b[-1])
    a[t > t2] = np.minimum(a[t > t2], b[-1])
    d = a @ wt
    assert np.diff(a, axis=0).max() < 1e-8 and np.max(abs(d[freeze] - (1 - lim))) < 1e-8
    return a, ix, w, d, r["goal"]


bank.design = banco544.design = design
if GROUP == "pausa":
    bank.curve = delayed

if __name__ == "__main__":
    if sys.argv[1] == "render":
        bank.main()
    elif sys.argv[1] == "masks":
        from propiedad555 import reference

        (WORK / "masks").mkdir(exist_ok=True)
        with ProcessPoolExecutor(
            int(os.getenv("MASKS", "5")), initializer=bank.renderer
        ) as pool:
            for s in pool.map(reference, SEEDS[GROUP]):
                print(s, flush=True)
    else:
        raise ValueError("render o masks")
