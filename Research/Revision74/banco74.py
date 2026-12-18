"""Seis películas por mano. Las cohortes nuevas se asignan antes de interpretar los videos."""

import os
import sys
from hashlib import sha256
from pathlib import Path

import banco72 as sim
import numpy as np

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build/r74"
ROOT = HOME
TRAIN = ("entrena", "verifica")
TEST = sim.TEST
COHORTS = {"ajuste": (3230001, 80), "mixto": (3240001, 160), "lento": (3250001, 80)}
SETS = {"entrena": range(3200001, 3200321), "verifica": range(3210001, 3210065)}
original = sim.series


def series(name, seed):
    training = name in TRAIN
    group = seed // 10000
    rng = np.random.default_rng([seed, 7465])
    # Distribución uniforme en cada subintervalo, sin informar de la banda al lector.
    z = [float(rng.uniform(1.25, 6.0)), float(rng.uniform(6.0, 9.5))]
    extras = []
    for j, (cfg, h, stage, amp) in enumerate(original(name, seed)):
        r = dict(cfg, key=sha256(f"74/{seed}/{j}".encode()).hexdigest()[:24])
        if j < 4 and group != 325:
            u = z[j // 2]
            r.update(virtual=u, goal=None if j % 2 else u)
        if training and j in (0, 2):
            # Cada recuperación posee una pareja detenida y otra con igual T90.
            r.update(mode="completa", flare=0.0, duration=1.0, ceiling=0.0)
            b = dict(
                r,
                key=sha256(f"74/{seed}/{j + 1 + 3 - j // 2}".encode()).hexdigest()[:24],
            )
            if (seed + j // 2) % 2:
                b.update(
                    mode="rebote",
                    flare=float(rng.uniform(0.025, 0.13)),
                    duration=float(rng.uniform(0.38, 2.6)),
                )
            else:
                factor = float(rng.uniform(0.48, 0.82))
                b.update(mode="debil", amp=r["amp"] * factor)
            extras.append((b, h, stage, amp))
        if training and j >= 4:
            break
        yield r, h, stage, amp
    yield from extras


def setup():
    global SETS, ROOT
    group = os.getenv("BANCO74", "escuela")
    if group != "escuela":
        a, n = COHORTS[group]
        SETS = {k: range(a + 1000 * i, a + 1000 * i + n) for i, k in enumerate(TEST)}
        ROOT = HOME / group
    ROOT.mkdir(exist_ok=True, parents=True)
    sim.ROOT = ROOT
    sim.SETS = SETS
    sim.series = series


if __name__ in ("__main__", "__mp_main__"):
    setup()

if __name__ == "__main__":
    action = sys.argv.pop(1)
    if not sys.argv[1:]:
        sys.argv[1:] = list(SETS)
    if action == "pintar":
        sim.main()
    elif action == "observar":
        import extraer72

        extraer72.main()
    else:
        raise ValueError(action)
