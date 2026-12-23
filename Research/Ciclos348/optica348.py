"""Control sin cámara. Color antes de iluminación, operador y códec."""

import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from simulador338 import optical

from banco348 import HERE, SETS, design, fields, init


def controls(h, r, curve, idx, w):
    # Ensayo factorial diagnóstico de la transformación de color. Se excluyen todas
    # las otras capas. Las cantidades sin límite son extensiones matemáticas.
    loc, abc, _ = h.layers[h.target]
    base = h.rest.reshape(-1, 3)[loc, :2].astype(float)
    a, b, c = abc[:, :, :2].astype(float) * r["tissue81"]

    def project(rgb):
        return np.column_stack(
            [
                (rgb[:, :, 1] - rgb[:, :, 0]) @ w,
                np.log(
                    np.maximum(rgb[:, :, 1], 1.0e-6) / np.maximum(rgb[:, :, 0], 1.0e-6)
                )
                @ w,
            ]
        )

    resting = project(base[None])
    tracks = []
    for j in range(0, len(curve), 20):
        u = (r["amp"] * curve[j : j + 20, idx])[..., None]
        y = base + u * (a + u * (b + u * c))
        if not j:
            firstOver = float((y[0] > 1).any(1) @ w)
            firstUnder = float((y[0] <= 0).any(1) @ w)
        tracks.append(
            np.column_stack(
                [project(y) - resting, project(y.clip(1.0e-6, 1)) - resting]
            )
        )
    result = {"outside": firstOver, "negative": firstUnder}
    for k, value in zip(
        ("linear", "log", "linearClipped", "logClipped"),
        np.concatenate(tracks).T,
        strict=True,
    ):
        crossings = (
            np.flatnonzero(value / value[0] <= 0.1 + 1.0e-8)
            if abs(value[0]) > 1.0e-8
            else []
        )
        result[k] = float(crossings[0] / 30) if len(crossings) else None
    return result


def pair(s):
    from banco323 import g

    tag, _, fam, T, _, arm, crf, _, t2, amps = design(s)
    first = s - (s - SETS[tag].start) % 96
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, s))
    h.baseMaps = {}
    cfg.update(hand=s, arm90=arm, exposure81=1.0, crf=crf)
    b.sim.material(h, cfg)
    n = round(cfg["start"] * 30)
    time = np.arange(-n, 301) / 30
    rr = []
    for k in range(4):
        goal = T if k < 2 else t2
        r = dict(
            cfg,
            goal=goal,
            virtual=goal,
            tissue81=amps[k % 2],
            family=fam,
            case="lento",
            mode="completa",
            soft=0.0,
            ceiling=0.0,
        )
        v, ix, w, d, _ = fields(h, r, time)
        assert np.flatnonzero(d[n:] <= 0.1 + 1e-8)[0] == round(goal * 30)
        amp, ideal = optical(h, r, v[n:], ix, w)
        rr.append(
            {
                "seed": s,
                "part": tag,
                "slot": k,
                "family": fam,
                "T": goal,
                "contrast": r["tissue81"],
                "amplitude": amp,
                "ideal": ideal,
                **controls(h, r, v[n:], ix, w),
            }
        )
    return rr


if __name__ == "__main__":
    with ProcessPoolExecutor(2, initializer=init) as pool:
        rows = [
            r
            for batch in pool.map(
                pair, [s for k in ("examen", "replica") for s in SETS[k]]
            )
            for r in batch
        ]
    with (HERE / "Optica348.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
