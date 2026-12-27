"""Resultados de las proyecciones de la malla densa. No se combinan las salidas."""

import json, csv
import numpy as np
from extraer545 import HERE
from relojes545 import Signals, COLUMN
from evaluar545 import outcomes


def summary(folder):
    d = Signals(folder / "test.npz")
    names = ["C25", "C81", "huella"]
    t = {
        k: np.load(folder / ("original.npy" if k == "C25" else k + ".npy"))
        for k in names
    }
    rng = np.random.default_rng(5459)
    h = len(d.ids)
    prev = None
    result = dict(
        hands=h,
        n=len(d.m),
        visible=int(d.hit.sum()),
        controls=int((d.y == 0).sum()),
        censored=int((d.y > d.post).sum()),
    )
    for k, p in t.items():
        ok = d.anatomy[:, COLUMN[k]]
        stats, fp = outcomes(d, p, ok)
        hit = (abs(p - d.y) < 0.5) & ok & d.hit
        if prev is None:
            prev = hit
            mistakes = fp
        diff = (hit.astype(int) - prev).reshape(h, 9).sum(1)
        dist = rng.choice(diff, (10000, h)).sum(1)
        stats.update(
            gained=int((hit & ~prev).sum()),
            lost=int((~hit & prev).sum()),
            newFP=int((fp & ~mistakes).sum()),
            net=int(diff.sum()),
            ci95=np.percentile(dist, [2.5, 97.5]).tolist(),
            handsWon=int((diff > 0).sum()),
            handsLost=int((diff < 0).sum()),
        )
        result[k] = stats
    rows = []
    for i, r in enumerate(d.m):
        rows.append(
            [
                r["seed"],
                r["crf"],
                r["case"],
                r["post"],
                r["T"],
                int(d.hit[i]),
                *[round(t[k][i], 6) if np.isfinite(t[k][i]) else "" for k in names],
                *[int(d.anatomy[i, COLUMN[k]]) for k in names],
            ]
        )
    return result, rows, d.ids


def run():
    out = {}
    hands = set()
    with (HERE / "Confirmacion545.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "banco mano crf caso segundos T90 visible C25 C81 huella tejido25 tejido81 tejidoHuella".split()
        )
        for k in ("inicial", "replica"):
            root = HERE / "matrices"
            r, rows, ids = summary(root if k == "inicial" else root / k)
            assert not (ids & hands)
            hands |= ids
            out[k] = r
            w.writerows([[k, *a] for a in rows])
    (HERE / "Confirmacion545.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    return out


if __name__ == "__main__":
    print(run())
