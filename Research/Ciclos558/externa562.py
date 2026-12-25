"""Auditoría geométrica posterior. No cambia las decisiones de los dos exámenes."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from camara558 import J, T, bank, prev, source, start, store, tiles, times
from nuevos562 import R
from optica559 import ambient, load
from paneles558 import HERE, NEW, seeds


def restrict(video, meta, points, active, x, y):
    """Segundo filtro de candidatos. Exige homogeneidad y separación del centro móvil."""
    ticks = np.rint((video[2] - meta["onset"]) * 30).astype(int)
    sel = np.searchsorted(ticks, np.rint(T * 30).astype(int)).clip(0, len(ticks) - 1)
    m = (
        video[1][sel, 1:190]
        .reshape(len(T), 21, 9, 12, 9, 3)[:, :, 1:8, :, 1:8]
        .transpose(0, 1, 3, 2, 4, 5)
        .reshape(len(T), 252, 49, 3)
    )
    b, g, r = m.astype("f").transpose(3, 0, 1, 2)
    neutral = (r <= 1.09 * g) & (r <= 1.12 * b) & (b > 12) & (r > 12) & (g > 12)
    clean = (neutral.mean(2) > 0.96) & (m.std(2).max(2) < 9.0)
    xy = points[:, 84]
    far = (xy[:, 0, None] - x[None, :]) ** 2 + (xy[:, 1, None] - y[None, :]) ** 2 > max(
        2.8 * 108 * meta["rad"], 40
    ) ** 2
    ok = active & clean & clean[1] & far
    both = (ok[:, x < 54].sum(1) >= 3) & (ok[:, x >= 54].sum(1) >= 3)
    return ok & both[:, None]


def sample(s):
    rows = json.loads((bank(s) / f"meta/{s}.json").read_text())
    with np.load(source(s) / f"masks/{s}.npz") as f:
        mask, steps = f["masks"], f["steps"]
        assert str(f["sha"]) == rows[1]["sha"]
    with np.load(store(s)) as f:
        pts = f["xy"][:, J]
    m = load(s)[2]
    pre = round(30 * times(s)[0])
    res = []
    for j in (0, 1, 2):
        r = rows[j]
        video = prev.frames(
            bank(s) / "clips" / (r["key"] + ".mp4"),
            round(r["start"] * 30) - pre,
            pre + 241,
        )
        take, valid, x, y = tiles(video, m[j], support=True)
        idx = np.rint((T + m[j]["onset"]) * 30).astype(int) - pre
        selected = valid & ((ambient(take[None])[1][0] > 0) & (idx <= 240))[:, None]
        strict = restrict(video, m[j], pts[j], selected, x, y)
        k = abs(steps[None, :] - idx[:, None]).argmin(1)
        touched = np.full(selected.shape, 4, dtype="uint8")
        for a in range(-2, 3):
            for b in range(-2, 3):
                xx = np.rint((x + a + 0.5) * mask.shape[2] / 108 - 0.5).astype(int)
                yy = np.rint((y + b + 0.5) * mask.shape[1] / 192 - 0.5).astype(int)
                touched = np.minimum(touched, mask[k[:, None], yy, xx])

        def audit(v):
            return [
                v.any(),
                v.any(1).sum(),
                v.sum(),
                (v & (touched <= 1)).sum(),
                (v & (touched <= 2)).sum(),
                (v & (touched == 3)).sum(),
            ]

        res.append([audit(selected), audit(strict)])
    return np.array(res)


if __name__ == "__main__":
    assert (HERE / "CiegoR562.json").exists()
    out = {}
    with ProcessPoolExecutor(6, initializer=start) as pool:
        for k in [*NEW, *R]:
            a = np.concatenate(list(pool.map(sample, seeds(k))))
            out[k] = dict(
                n=len(a),
                campos=[
                    "archivos",
                    "muestras",
                    "parches",
                    "huella",
                    "objetivo",
                    "vecino",
                ],
                antes=a[:, 0].sum(0).tolist(),
                despues=a[:, 1].sum(0).tolist(),
            )
            print(k, out[k]["antes"], out[k]["despues"], flush=True)
    (HERE / "Exterior562.json").write_text(json.dumps(out, indent=2) + "\n")
