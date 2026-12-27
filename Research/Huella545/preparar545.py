"""Exportar resúmenes de curvas por brazo. La evaluación de posición es independiente."""

import json, sys
import joblib
import numpy as np
from extraer545 import WORK, SEEDS
from huella545 import probabilities, masks, anchor_mask, audit, support, FIXED
from gradiente545 import profiles, NAMES
from extraer543 import geometry
from analisis544 import anatomy
from malla545 import C25, A25


def records(group):
    model = joblib.load(WORK / "spatial.local")
    model.n_jobs = 1
    samples = []
    targets = []
    scales = []
    meta = []
    delta = []
    spatial = []
    for seed in SEEDS[group]:
        pair = masks(seed)
        with np.load(WORK / f"data/{seed}.npz") as z:
            rows = json.loads(str(z["meta"]))
            raw = z["raw"]
            positions = z["xy"]
            xs = z["x"]
            p = probabilities(model, z["desc"])
        assert all(r["seed"] == seed for r in rows)
        # Una permutación por mano. No se introduce el identificador entre las entradas.
        shuffle = np.random.default_rng([545, seed]).permutation(169)
        for r, x, patches, pr, xy in zip(rows, xs, raw, p, positions):
            res, contrast = profiles(x, patches, pr, shuffle)
            samples.append({k: res[k][0] for k in NAMES})
            targets.append([res[k][1] for k in NAMES])
            delta.append([contrast[k] for k in [*FIXED, "huella"]])
            meta.append(r)
            scales.append([x[:, 140].max(), x[11:22, 132].mean()])
            # Solo para auditar, se conserva la misma prueba de propiedad de 544.
            ok = []
            for ids in (C25, A25):
                geo = geometry(x[: len(xy)], xy[:, ids], r, *pair)
                ok.append(anatomy([r], [geo], [x[: len(xy), 140]], "corto")[0])
            # Para el soporte aprendido, se exige pertenencia del centro y de al menos
            # el 80% de las posiciones retenidas al dedo que corresponde.
            for name in ("C81", "A169", "huella", "centro"):
                ids = np.flatnonzero(support(name, pr) > 0)
                if not len(ids):
                    ok.append(False)
                    continue

                def at(pos):
                    frame = np.rint(
                        (x[: len(pos), 140] + r["onset"] - r["pre"]) * 30
                    ).astype(int)
                    mask, steps = pair
                    iy = np.argmin(abs(frame[:, None] - steps), axis=1)
                    pix = np.rint((pos + 0.5) * mask.shape[2] / 108 - 0.5).astype(int)
                    a, b = pix.transpose(2, 0, 1)
                    active = (
                        (frame >= steps[0])
                        & (frame <= steps[-1])
                        & (x[: len(pos), 140] >= 0.6)
                    )
                    c = mask[
                        iy[:, None],
                        b.clip(0, mask.shape[1] - 1),
                        a.clip(0, mask.shape[2] - 1),
                    ]
                    c[
                        (a < 0) | (a >= mask.shape[2]) | (b < 0) | (b >= mask.shape[1])
                    ] = 4
                    hit = (c[:, 84] <= 1) & ((c[:, ids] <= 2).mean(1) >= 0.8)
                    return active.sum() >= 5 and hit[active].mean() >= 0.8

                ok.append(at(xy))
            spatial.append(ok)
            if group == "test":
                yield "audit", audit(anchor_mask(pair, r), r, pr)
        if seed % 20 == 0:
            print(group, seed, flush=True)
    data = {k: np.stack([r[k] for r in samples]).astype("f") for k in NAMES}
    yield (
        "ready",
        dict(
            **data,
            delta=delta,
            meta=json.dumps(meta),
            valid=targets,
            quality=scales,
            spatial=spatial,
        ),
    )


def prepare(group):
    stats = []
    for kind, row in records(group):
        if kind == "audit":
            stats.append(row)
        else:
            fields = (
                {"area_" + k: np.stack([r[k] for r in stats]) for k in stats[0]}
                if stats
                else {}
            )
            np.savez_compressed(WORK / (group + ".npz"), **row, **fields)
    print("OK", group, flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        prepare(name)
