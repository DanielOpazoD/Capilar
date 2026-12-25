"""Rellenos lentos. En el panel suave la detención se alcanza sin corte abrupto."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from paneles558 import WORK as ROOT
from paneles558 import seeds

group = os.environ["PANEL"]
os.environ["SERIE"] = "control"
import banco555 as b  # noqa: E402

WORK = ROOT / group
bank = b.bank
bank.ROOT = WORK / "banco"
SEEDS = seeds(group)
bank.GROUPS = b.referencia540.GROUPS = {"examen": SEEDS}
b.referencia540.WORK = WORK


def design(s):
    p = b.orig(s)
    rng = np.random.default_rng([558, s])
    lo, hi = [
        (90, 134),
        (135, 164),
        (165, 179),
        (180, 194),
        (195, 209),
        (210, 224),
        (225, 237),
        (241, 255),
    ][p["cell"]]
    p["goal"] = int(rng.integers(lo, hi + 1)) / 30.0
    if group.startswith("b"):
        lo, hi = [
            (40, 88),
            (90, 144),
            (145, 179),
            (180, 194),
            (195, 209),
            (210, 224),
            (225, 237),
            (241, 255),
        ][p["cell"]]
        p["goal"] = int(rng.integers(lo, hi + 1)) / 30.0
        p["contrast"] = round(float(rng.uniform(1.0, 2.8)), 4)
        if (s % 4) == 0:
            p["limit"] = round(float(rng.uniform(0.82, 0.899)), 5)
    if group == "suave":
        p["limit"] = round(float(rng.uniform(0.82, 0.899)), 5)
        p["contrast"] = round(float(rng.uniform(1.0, 2.7)), 4)
    return p


def soft(h, r, t):
    if not r["ceiling"]:
        return b.previous(h, r, t)
    # Alcanzar el límite asintóticamente con monotonía local y normalizar exactamente al último cuadro.
    a, ix, w, d, _ = b.previous(h, dict(r, ceiling=0), t)
    y = 1.0 - d
    lim = 1.0 - r["ceiling"]
    first = min(0.67, lim - 0.12)
    if y[-1] < lim:
        raise ValueError("Sin margen")
    start = np.interp(first, y, t)
    last = np.interp(lim, y, t)
    u = np.maximum(0, t - start)
    k = 1.0 / max(last - start, 0.10)
    tt = np.where(
        t < start, t, start + (last - start) * np.expm1(-k * u) / np.expm1(-k * u[-1])
    )
    tt[-1] = last
    z = np.stack([np.interp(tt, t, c) for c in a.T], 1)
    residual = z @ np.bincount(ix, weights=w, minlength=13)
    assert np.diff(z, axis=0).max() < 1e-7 and abs(residual[-1] - r["ceiling"]) < 1e-7
    return z, ix, w, residual, r["goal"]


def variants(h, r, t):
    if (r["hand"] % 4) == 0:
        return soft(h, r, t)
    return b.previous(h, r, t)


bank.design = design
if group.startswith("b"):
    bank.curve = variants
if group == "suave":
    bank.curve = soft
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
