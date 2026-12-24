"""Diagnóstico separado de sensibilidad temporal con tres velocidades conocidas."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import numpy as np
import trios415 as tr

ROOT = tr.ROOT.parents[1] / "ciclos420" / "velocidad"
SEEDS = range(31004001, 31004013)
TIMES = (6.5, 7.5, 8.5)


def configure():
    tr.ROOT = ROOT
    tr.SEEDS = SEEDS
    tr.GROUPS = {"examen": SEEDS}


def prepare():
    configure()
    tr.renderer()


def generate(seed):
    with patch.object(tr, "schedule", return_value=(TIMES, None)):
        return tr.make(seed, include_stop=False)


def render():
    for name in ["meta", "clips"]:
        (ROOT / name).mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(3, initializer=prepare) as pool:
        for seed in pool.map(generate, SEEDS):
            print(seed, flush=True)


def initialize():
    configure()
    tr.initialize()


def extract():
    rows = []
    for seed in SEEDS:
        scene = json.loads((ROOT / f"meta/{seed}.json").read_text())
        assert len(scene) == 24 and {r["seed"] for r in scene} == {seed}
        assert len({r["prefix"] for r in scene}) == 1
        rows.extend(scene)
    idx = tr.indices(rows)
    assert idx.shape == (96, 3)
    assert np.unique(idx).size == len(rows) == 288
    arrays = {
        k: np.array([r[k] for r in rows])
        for k in (
            "seed",
            "T",
            "key",
            "sha",
            "motion",
            "crf",
            "light",
            "glove",
            "start",
            "contrast",
            "family",
        )
    }
    assert (arrays["T"][idx] == TIMES).all()
    for k in ["seed", "motion", "crf", "light", "glove", "start", "contrast", "family"]:
        assert (arrays[k][idx] == arrays[k][idx[:, 0], None]).all()
    pairs = tr.same_time_pairs(rows)
    assert pairs.shape == (144, 2) and np.unique(pairs).size == len(rows)
    hill, double = pairs.T
    for k in ("T", "seed", "motion", "crf", "light", "glove", "start", "contrast"):
        assert (arrays[k][hill] == arrays[k][double]).all()
    assert (arrays["family"][hill] == "hill").all() and (
        arrays["family"][double] == "doble"
    ).all()
    arrays["formas"] = pairs
    arrays["trios"] = idx
    arrays["double"] = arrays["family"] == "doble"
    with ProcessPoolExecutor(3, initializer=initialize) as pool:
        profiles = []
        starts = []
        for i, obs in enumerate(pool.map(tr.capture, rows)):
            if obs is None:
                profiles.append(None)
                starts.append(-1.0)
            else:
                start, profile = obs
                profiles.append(profile)
                starts.append(start)
            if i % 48 == 47:
                print(i + 1, flush=True)
    initialize()
    arrays["origin"] = np.array(starts)
    arrays["valid"] = arrays["origin"] >= 0
    arrays["X"] = np.concatenate(
        [tr.features(profiles[i : i + 48]) for i in range(0, len(rows), 48)]
    )
    assert arrays["X"].shape == (288, 38, 124) and np.isfinite(arrays["X"]).all()
    tmp = ROOT / "tmp.npz"
    np.savez_compressed(tmp, **arrays)
    tmp.replace(ROOT / "velocidad424.npz")
    print(
        "Válidos",
        arrays["valid"].sum(),
        "archivos distintos",
        len(set(arrays["sha"])),
        flush=True,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Se requieren comprobaciones activas")
    {"render": render, "extract": extract}[sys.argv[1]]()
