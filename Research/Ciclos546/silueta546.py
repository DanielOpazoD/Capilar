"""Geometría de la silueta inmediatamente antes de la retirada. Solo para supervisión y auditoría."""

import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import banco545
from grupos544 import GROUPS

Z = Path(__file__).resolve().parents[2] / "build/ciclos546"
BANDS = {
    "spatial": GROUPS["val"],
    "examen": range(31092001, 31092097),
    "replica": range(31093001, 31093065),
    "ondas": range(31094001, 31094033),
}


def one(s):
    from banco323 import g

    first = next(v.start for v in BANDS.values() if s in v)
    g.SEEDS = range(first, first + 96)
    g.setup()
    cfg, h, _, _ = next(g.base.series(g.base.NAME, s))
    occ = np.zeros(h.owner.shape, "uint8")
    occ.flat[h.operator(0.0)[0]] = 1
    assert occ.sum() > 0 and np.any(occ & (h.owner == h.target))
    np.savez_compressed(
        Z / f"sil/{s}.npz", occlusion=occ, target=h.target, n=h.n, start=cfg["start"]
    )
    return s


if __name__ == "__main__":
    (Z / "sil").mkdir(exist_ok=True)
    with ProcessPoolExecutor(3, initializer=banco545.bank.renderer) as pool:
        for s in pool.map(one, [s for k in sys.argv[1:] for s in BANDS[k]]):
            print(s, flush=True)
