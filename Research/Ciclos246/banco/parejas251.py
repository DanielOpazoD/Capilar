"""Cotejar posibles empates de las entradas de recuperación y control, sin clasificador."""

from collections import defaultdict
from itertools import product
from pathlib import Path

import numpy as np
from prefijos import get, write

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "build/ciclos246/banco"
GROUPS = {"173": 2304, "deriva": 192, "estres": 1536}


def compare(a, b, batch, load_raw):
    same_video = a["sha"] == b["sha"]
    i, j = a["idx"], b["idx"]
    if i is None or j is None:
        assert not same_video or i is j is None
        return same_video, None, None, None
    assert batch["keys"][i] == a["key"] and batch["keys"][j] == b["key"]
    assert a["key"] != b["key"]
    same_atlas = np.array_equal(batch["atlas"][i], batch["atlas"][j])
    same_values = same_atlas and all(
        np.array_equal(v[i], v[j])
        for k, v in batch.items()
        if k not in ("keys", "atlas")
    )
    same_track = a["onset"] == b["onset"] and np.array_equal(load_raw(a), load_raw(b))
    assert not same_video or (same_track and same_values)
    assert not same_track or same_atlas
    return same_video, same_track, same_atlas, same_values


def inspect(name, folder, expected):
    rows = get(folder / "Lecturas.json")
    groups = defaultdict(list)
    materials = {}
    for row in rows:
        with np.load(folder / "raw" / (row["key"] + ".npz"), allow_pickle=False) as f:
            row["sha"] = f["digest"].item()
            if row["idx"] is not None:
                assert f["start"].item() == row["onset"]
                materials[row["key"]] = f["x"]
        groups[row["seed"]].append(row)

    with np.load(folder.parents[1] / f"previo{name}.npz", allow_pickle=False) as file:
        batch = dict(file)
    assert len(batch) == 24
    same = {k: [] for k in ("mp4", "track", "atlas", "allNumeric")}
    count = aligned = 0
    for seed, cases in groups.items():
        positive = [r for r in cases if r["T"] is not None]
        controls = [r for r in cases if r["T"] is None]
        for a, b in product(positive, controls):
            count += 1
            result = compare(a, b, batch, lambda row: materials[row["key"]])
            aligned += int(result[1] is not None)
            for field, match in zip(same, result, strict=True):
                if match:
                    same[field].append([seed, a["slot"], b["slot"]])
    assert count == expected
    return {"comparisons": count, "bothWithProfile": aligned, "identical": same}


def main():
    assert __debug__
    report = {k: inspect(k, W / k, n) for k, n in GROUPS.items()}
    integrity = get(HERE / "Integridad.json")
    for k, rows in report.items():
        assert sorted(rows["identical"]["mp4"]) == sorted(
            integrity["banks"][k]["identical"]
        )
    write(HERE / "Parejas.json", report)
    print("4032 comparaciones de entradas dentro de las mismas 240 manos")


if __name__ == "__main__":
    main()
