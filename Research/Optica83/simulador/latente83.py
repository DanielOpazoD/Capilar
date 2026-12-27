"""Objetivo de entrenamiento únicamente. Usa dos bancos publicados de la ronda anterior."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import peliculas82 as source

TARGET = source.ROOT.parent / "r83" / "latente.npz"
GRID = 0.50 + 0.25 * np.arange(38)
GROUPS = ("ajuste", "prueba")


def export_hand(pair):
    group, seed = pair
    assert group in GROUPS and seed in source.SETS[group]
    rows = json.loads((source.ROOT / group / f"{seed}.json").read_text())
    keys = []
    d = np.zeros((10, 38), dtype=np.float32)
    valid = np.zeros(10, dtype=bool)
    shifts = np.zeros(10)
    for j, ((r, h, _, _), rec) in enumerate(
        zip(source.series(group, seed), rows, strict=True)
    ):
        assert (rec["index82"], rec["seed"], rec["key"], rec["T"]) == (
            j,
            seed,
            r["key"],
            r["goal"],
        )
        keys.append(rec["key"])
        t = np.arange(-round(30 * r["start"]), 301) / 30
        deficit = source.sim.fields(h, r, t)[3]
        if j == 3:
            clean = deficit
        if j >= 8:
            np.testing.assert_array_equal(clean, deficit)
        with np.load(source.ROOT / "raw" / (rec["key"] + ".npz")) as f:
            assert f["digest"].item() == rec["sha"]
            if f["x"].size:
                valid[j] = True
                shifts[j] = float(f["start"]) - r["start"]
                q = GRID + shifts[j]
                assert t[0] <= q.min() <= q.max() <= t[-1]
                d[j] = np.interp(q, t, deficit)
                if j >= 8:
                    np.testing.assert_array_equal(
                        d[j], np.interp(q, t, clean).astype("f")
                    )
    return keys, d, valid, shifts


def main():
    hands = [(g, s) for g in GROUPS for s in source.SETS[g]]
    assert len(hands) == 150
    with ProcessPoolExecutor(3, initializer=source.sim.pool_init) as pool:
        result = list(pool.map(export_hand, hands))
    keys, d, valid, shifts = (np.concatenate(x) for x in zip(*result))
    assert len(set(keys)) == 1500 and d.shape == (1500, 38)
    assert np.isfinite(d).all() and not d[~valid].any()
    print(
        "Perfiles válidos",
        valid.sum(),
        "Rango d",
        d.min(),
        d.max(),
        "Desfases",
        shifts.min(),
        shifts.max(),
    )
    for j in (8, 9):
        mask = valid[3::10] & valid[j::10]
        print(
            j,
            "pares válidos",
            mask.sum(),
            "distintos por inicio",
            np.sum(np.any(d[j::10][mask] != d[3::10][mask], axis=1)),
        )
    tmp = TARGET.with_suffix(".tmp.npz")
    np.savez(tmp, keys=keys, d=d)
    tmp.replace(TARGET)


if __name__ == "__main__":
    main()
