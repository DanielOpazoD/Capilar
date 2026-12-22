"""Contrastar la aproximación de 320 puntos con todos los píxeles del tejido ideal."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from simulador338 import SEEDS, B, design, fields, setup


def full(h, r, c, ids, w):
    loc, abc, _ = h.layers[h.target]
    rest = h.rest.reshape(-1, 3)[loc, :2].astype(float)
    a, b, d = abc[:, :, :2].astype(float) * r["tissue81"]

    def signal(v):
        p = (r["amp"] * v[:, ids])[..., None]
        im = np.clip(rest + p * (a + p * (b + p * d)), 1e-6, 1)
        return np.log(im[:, :, 1] / im[:, :, 0]) @ w * 100

    end = signal(np.zeros((1, 13)))[0]
    # Bloques cortos para limitar memoria. Se conserva el primer cruce incluso con rebote.
    q = np.concatenate([signal(c[j : j + 25]) for j in range(0, len(c), 25)]) - end
    hit = np.flatnonzero(q / q[0] <= 0.1 + 1e-8)
    return {
        "idealFull": hit[0] / 30 if hit.size else None,
        "amplitudeFull": q[0],
        "maximumRecovery": float(1 - np.min(q / q[0])),
        "initialOutside": round(
            float(
                np.mean(
                    ((rest + (r["amp"] * (a + r["amp"] * (b + r["amp"] * d)))) > 1).any(
                        1
                    )
                )
            ),
            6,
        ),
    }


def hand(seed):
    from banco323 import g

    cfg, h, _, _ = next(g.base.series(g.base.NAME, seed))
    _, T, arm, limit = design(seed)
    n = round(cfg["start"] * 30)
    rows = json.loads((B / f"meta/{seed}.json").read_text())
    out = []
    for a in rows:
        if a["camera"] != "perfil" or a["family"] == "nula":
            continue
        assert a["start"] == n / 30
        stop = a["T"] is None
        r = dict(
            cfg,
            arm90=arm,
            exposure81=1.0,
            hand=seed,
            goal=a["T"],
            virtual=T,
            tissue81=a["contrast"],
            family=a["family"],
            case="parada" if stop else "lento",
            mode="brusca" if stop else "completa",
            soft=0.0,
            ceiling=limit if stop else 0.0,
        )
        y, ix, w, d, _ = fields(h, r, np.arange(-n, 301) / 30)
        assert np.allclose(y[n:] @ np.bincount(ix, weights=w, minlength=13), d[n:])
        assert abs(w.sum() - 1) < 1e-5
        out.append(
            {
                k: a[k]
                for k in ("key", "seed", "family", "contrast", "T", "limit", "opticalT")
            }
            | full(h, r, y[n:], ix, w)
        )
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(2, initializer=setup) as pool:
        rows = [r for part in pool.map(hand, SEEDS) for r in part]
    assert len(rows) == 400
    with (B / "Optica338.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
