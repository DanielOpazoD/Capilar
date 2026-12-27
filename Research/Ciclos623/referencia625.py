"""Reproducir 621 y su reloj previo a la abstención en cada señal independientemente."""

import os
import sys
from pathlib import Path

import numpy as np
import torch
from camara619 import fingerprints, partial
from combinar616 import combine
from decision611 import decide
from decision617 import read
from decision621 import restrict
from inferir616 import WORK as OLD

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos623"
FIT = (
    "central618",
    "luz618",
    "par618",
    "swift618",
    "tono618",
    "control619",
    "luz619",
    "tono619",
    "swift619",
)
CHECK = tuple(
    b + str(k) for k in [620, 621] for b in ("control", "luz", "tono", "swift")
)
TEST = ("general627", "luz627", "par627", "swift627", "tono627")


FOLLOWUP = tuple(k.replace("627", "629") for k in TEST)


def blocks(bank):
    if bank not in FIT + CHECK + TEST + FOLLOWUP:
        raise ValueError("Serie desconocida")
    root = OLD if bank in FIT + CHECK else WORK
    parts = sorted((root / bank).glob("raw*.npz"))
    if not parts:
        raise FileNotFoundError(bank)
    for part in parts:
        with np.load(part, allow_pickle=False) as data:
            a = [data[k] for k in ("z", "q", "pos")]
        for i in range(0, len(a[0]), 192):
            yield tuple(v[i : i + 192] for v in a)


def reference(t, s, v, o, n):
    previous = decide(t, s, v, o, "612R")
    unfiltered, r = combine(t, s, o, n)
    clock = partial(unfiltered, n["camera"])
    d = restrict(
        previous, partial(read(t, s, v, o, n, "618"), n["camera"]), o, n, "621"
    )
    return {
        "b": d,
        "clock": clock,
        "before": unfiltered,
        "rank": r,
        "t": t,
        "s": s,
        "v": v,
        "score": o["score"],
        "mixed": o["mixed"],
        "amp": o["amplitude"],
        "oldTime": o["time"],
        "sd": o["sd"],
        "est": n["t"],
        "minSupport": n["worst"],
        "support": n["support"],
        "oldResidual": 1 - o["residual"],
        "predResidual": n["residual"],
        "prior": n["prior"],
        "spread": n["spread"],
        "shift": n["dt"],
        "motion": n["motion"],
        "scale": n["scale"],
        "oldMixed": n["mixed"],
    }


def cache(bank):
    src = OLD if bank in FIT + CHECK else WORK
    with np.load(src / f"{bank}_607.npz") as f:
        t, s, v = [f[k] for k in ("t", "score", "valid")]
    with np.load(src / f"{bank}_indicadores.npz") as f:
        o = dict(f)
    with np.load(src / f"{bank}_616.npz") as f:
        n = dict(f)
    batches = [
        fingerprints(*args, device=os.environ.get("CAPILAR_616", "cpu"))
        for args in blocks(bank)
    ]
    n["camera"] = np.concatenate(batches)
    np.testing.assert_allclose(n["camera"][:, 0], n["t"], atol=0.0002, rtol=0)
    result = reference(t, s, v, o, n)
    assert not np.any(np.isfinite(result["b"]) & ~v)
    if bank in CHECK[-4:]:
        np.testing.assert_allclose(
            result["b"],
            np.load(src / f"{bank}_621.npy"),
            rtol=0,
            atol=0.0002,
            equal_nan=True,
        )
    np.savez(WORK / f"{bank}_ref625.npz", **result)
    print(bank, len(t), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(3)
    for k in sys.argv[1:] or FIT + CHECK:
        cache(k)
