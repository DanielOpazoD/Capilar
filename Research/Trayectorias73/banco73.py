"""Tripletes de desarrollo y un examen independiente con el generador inalterado de 72."""

import sys
from hashlib import sha256
from pathlib import Path

import banco72 as sim
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r73"
ROOT.mkdir(exist_ok=True, parents=True)
TRAIN = ("entrena", "verifica")
TEST = sim.TEST
SETS = {
    k: range(n, n + size)
    for k, n, size in [
        ("entrena", 3100001, 192),
        ("verifica", 3101001, 32),
        ("examen", 3110001, 160),
        ("replica", 3111001, 160),
    ]
}
original = sim.series


def series(name, seed):
    if name not in TRAIN:
        yield from original(name, seed)
        return
    rng = np.random.default_rng([seed, 7312])
    bursts = []
    for j, (r, h, stage, amp) in enumerate(original(name, seed)):
        if j == 4:
            break
        cfg = dict(r, key=sha256(f"73/{seed}/{j}".encode()).hexdigest()[:24])
        if j % 2 == 0:
            cfg.update(mode="completa", flare=0.0, ceiling=0.0, duration=1.0)
            b = dict(
                cfg,
                key=sha256(f"73/{seed}/{j}/b".encode()).hexdigest()[:24],
                mode="rebote",
                flare=float(rng.uniform(0.015, 0.125)),
                duration=float(rng.uniform(0.42, 2.5)),
            )
            bursts.append((b, h, stage, amp))
        yield cfg, h, stage, amp
    yield from bursts


def setup():
    sim.ROOT = ROOT
    sim.SETS = SETS
    sim.series = series


if __name__ in ("__main__", "__mp_main__"):
    setup()

if __name__ == "__main__":

    mode = sys.argv.pop(1)
    if mode == "pintar":
        sim.main()
    elif mode == "observar":
        import extraer72

        extraer72.main()
    else:
        raise ValueError(mode)
