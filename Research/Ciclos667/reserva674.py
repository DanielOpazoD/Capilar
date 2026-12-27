"""Examen sin selección por confianza. Admisiones heredadas de 663C."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
from banco630 import _simulate

from banco671 import WORK, make


def assemble(key, start, extra=False):
    if key == "mixto":
        data = []
        for seed in range(start, start + 32):
            rows, _, obs, tone, drift = _simulate((17200000, seed))
            for cam, z in zip(
                ("base", "tono", "deriva"), (obs["z"], tone, drift), strict=True
            ):
                for i, r in enumerate(rows):
                    if (i == 0 or seed % 16 == 0) != extra:
                        data.append(
                            (
                                z[i],
                                obs["q"][i],
                                obs["pos"][i],
                                r["verdad"] or (9 if i == 7 else np.inf),
                                r["origen"],
                                cam,
                                seed,
                            )
                        )
        return tuple(np.asarray(a) for a in zip(*data, strict=True))
    z, q, pos, t, _, k = make(key, start)
    group = start + np.arange(len(k)) // (len(k) // 32)
    mask = ((k == "llega") | (group % 16 == 0)) != extra
    return tuple(
        a[mask]
        for a in (
            z,
            q,
            pos,
            t,
            np.repeat(key, len(k)),
            np.repeat("nueva", len(k)),
            group,
        )
    )


def jobs(extra=False):
    for key, first, count in [
        ("mixto", 17200000, 2048),
        ("factorial", 17300000, 512),
        ("borde", 17400000, 512),
    ]:
        for start in range(first, first + count, 32):
            yield (
                key,
                start,
                WORK / ("controles674" if extra else "674") / f"{start}.npz",
            )


def compute(job):
    from base671 import read_batch

    torch.set_num_threads(1)
    key, start, path = job
    z, q, pos, t, g, c, f = assemble(key, start, path.parent.name == "controles674")
    old = read_batch(z, q, pos)
    np.savez(path, z=z, q=q, pos=pos, t=t, g=g, c=c, f=f, old=old)
    return start


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--controles", action="store_true")
    extra = parser.parse_args().controles
    next(jobs(extra))[2].parent.mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        for v in pool.map(compute, [job for job in jobs(extra) if not job[2].exists()]):
            print(v, flush=True)
