"""Manos y tiempos nuevos, con variación de luz, códec, movimiento y operador."""

from pathlib import Path
import numpy as np
import banco520 as b

b.ROOT = Path(__file__).resolve().parents[2] / "build/ciclos528/banco"
b.GROUPS = {
    k: range(31074001 + i * 1000, 31074001 + i * 1000 + n)
    for i, (k, n) in enumerate(
        [
            ("ajusteA", 72),
            ("ajusteB", 72),
            ("validacion", 24),
            ("desarrollo", 24),
            ("examen", 24),
            ("replica", 24),
            ("extra", 24),
        ]
    )
}
BANDS = (
    (22, 29),
    (30, 35),
    (36, 41),
    (42, 48),
    (49, 54),
    (55, 60),
    (61, 75),
    (76, 255),
)


def design(seed):
    tag = next(k for k, v in b.GROUPS.items() if seed in v)
    j = seed - b.GROUPS[tag].start
    cell = int(np.random.default_rng([532, seed - j % 8]).permutation(8)[j % 8])
    lo, hi = BANDS[cell]
    g = np.random.default_rng([seed, 532])
    f = int(g.integers(lo, hi + 1))
    return dict(
        tag=tag,
        cell=cell,
        goal=f / 30,
        band=cell,
        limit=float(g.choice([0.89, 0.895])),
        family=str(g.choice(["doble", "weibull"])),
        light=str(g.choice(["estable", "descenso", "inversa", "rebote"])),
        motion=int(g.integers(2)),
        contrast=float(g.choice([1.1, 1.8, 2.65])),
        arm=2 * int(g.integers(2)),
        neighbor=bool(g.integers(2)),
    )


b.design = design
if __name__ == "__main__":
    b.main()
