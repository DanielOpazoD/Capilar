"""Segunda cohorte. Mismo generador sellado, semillas nuevas y estratos temporales remuestreados."""

import banco514 as b

b.ROOT = b.ROOT.parent / "replica514r"
b.GROUPS = {"desarrollo": range(0)}
for i, tag in enumerate(("examen", "replica", "extra")):
    start = 31061001 + i * 1000
    b.GROUPS[tag] = range(start, start + 8)
original = b.design


def design(seed):
    import numpy as np

    p = original(seed)
    lo, hi = b.RANGES[p["tag"]][p["cell"]]
    frame = int(np.random.default_rng([5142, seed]).integers(lo, hi + 1))
    p.update(
        band=int(frame >= 225) + int(frame >= 240) + int(frame > 255), goal=frame / 30
    )
    return p


b.design = design
if __name__ == "__main__":
    b.main()
