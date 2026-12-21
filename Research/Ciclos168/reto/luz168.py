"""Referencia material de color bajo iluminación fija a partir de la escena original."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from time import monotonic, sleep
from unittest.mock import patch

import estres90
import numpy as np
import peliculas82 as src
import simetrico90
from banco68 import atlas
from latente83 import GRID

import generar168

ROOT = Path(__file__).resolve().parents[3] / "build"
OUT = ROOT / "ciclos168" / "luz"
BANKS = (*map(str, (173,)), "estres")


def read(path):
    return json.loads(path.read_text())


@lru_cache(maxsize=None)
def plan(bank):
    if bank == "simetrico":
        return simetrico90.ROOT, {"reto": simetrico90.SEEDS}
    if bank == "estres":
        return generar168.ROOT, {"reto": generar168.SEEDS}
    n = int(bank)
    home = ROOT / f"ciclos{84 if n < 90 else 90 if n < 96 else 96 if n < 102 else 102 if n < 108 else 108 if n < 114 else 114 if n < 120 else 120 if n < 126 else 126 if n < 132 else 132 if n < 138 else 138 if n < 144 else 144 if n < 150 else 150 if n < 156 else 156 if n < 162 else 162 if n < 168 else 168}"
    groups = {}
    for arm, ids in read(home / "sets.json")[bank].items():
        groups[arm] = range(ids[0], ids[-1] + 1)
        assert list(groups[arm]) == ids
    return home / bank, groups


def scene(bank, arm, seed):
    folder, groups = plan(bank)
    batch = read(folder / arm / f"{seed}.json")
    if arm == "reto":
        design = simetrico90.design if bank == "simetrico" else generar168.design
        with patch.object(estres90, "design", design):
            states = list(estres90.series(arm, seed))
    else:
        with patch.object(src, "SETS", groups):
            states = list(src.series(arm, seed))
    assert len(states) == len(batch)
    return states, batch


def interpolate(clock, y, q):
    assert clock[0] <= q.min() <= q.max() <= clock[-1]
    return np.stack([np.interp(q, clock, a) for a in y.T], axis=1)


def encode(x):
    return (255 * np.clip(x, 0, 1) ** (1 / 2.2)).astype("f")


def diffuse(material, r, y):
    # Mantener la respuesta material. Sin ganancias de sensor, parpadeo ni luz especular.
    rest, basis = material
    u = r["amp"] * y
    delta = sum(np.einsum("ijc,tj->tic", basis[k], u ** (k + 1)) for k in range(3))
    return (rest + r["tissue81"] * delta) * r["atten69"]


def one(args):
    bank, arm, seed = args
    folder, _ = plan(bank)
    states, rows = scene(bank, arm, seed)
    material = atlas(states[0][1], states[0][0])
    n = len(rows)
    out = dict(
        keys=np.asarray([r["key"] for r in rows]),
        rgb=np.zeros((n, 38, 13, 3), "f"),
        rest=np.zeros((n, 13, 3), "f"),
        d=np.zeros((n, 38), "f"),
        valid=np.zeros(n, bool),
        canonical=np.zeros((n, 38), "f"),
        rgbCanonical=np.zeros((n, 38, 13, 3), "f"),
    )
    for j, ((r, h, stage, amplitude), rec) in enumerate(zip(states, rows, strict=True)):
        assert h is states[0][1]
        assert (
            seed,
            j,
            r["key"],
            r["goal"],
            stage,
            amplitude,
            r["tissue81"],
            r["atten69"],
            r["start"],
            r["law61"],
        ) == (
            rec["seed"],
            rec["index82"],
            rec["key"],
            rec["T"],
            rec["condition"],
            rec["amplitude"],
            rec["tissue81"],
            rec["atten"],
            rec["start"],
            rec["law"],
        )
        clock = np.arange(-round(30 * r["start"]), 301) / 30
        y, _, _, d, _ = src.sim.fields(h, r, clock)
        with np.load(folder / "raw" / (rec["key"] + ".npz"), allow_pickle=False) as f:
            assert f["digest"].item() == rec["sha"]
            start = float(f["start"])
        out["rest"][j] = encode(material[0] * r["atten69"])
        out["canonical"][j] = np.interp(GRID, clock, d)
        out["rgbCanonical"][j] = encode(
            diffuse(material, r, interpolate(clock, y, GRID))
        )
        if start != -1:
            q = GRID + (start - r["start"])
            out["valid"][j] = True
            out["d"][j] = np.interp(q, clock, d)
            out["rgb"][j] = encode(diffuse(material, r, interpolate(clock, y, q)))
        # El mismo tejido sin variaciones de luz tiene el mismo color de referencia.
        if arm == "reto" and j >= 2 or arm != "reto" and j >= 8:
            ref = j % 2 if arm == "reto" else 3
            for k in ("rest", "canonical", "rgbCanonical"):
                np.testing.assert_array_equal(out[k][j], out[k][ref])
        if r["case"] == "nulo":
            assert np.max(np.abs(out["rgbCanonical"][j] - out["rest"][j])) < 1e-4
    return out


def merge(bank, parts):
    folder, _ = plan(bank)
    data = {k: np.concatenate([a[k] for a in parts]) for k in parts[0]}
    n = len(data["keys"])
    assert len(set(data["keys"])) == n
    for k, v in data.items():
        if k != "keys":
            assert np.isfinite(v).all()
    for k in ("rgb", "d"):
        assert not data[k][~data["valid"]].any()
    if bank != "estres":
        with np.load(folder / "referencia.npz", allow_pickle=False) as old:
            for k in ("keys", "d"):
                np.testing.assert_array_equal(old[k], data[k])
    path = OUT / (bank + ".npz")
    if not path.exists():
        tmp = OUT / (bank + ".tmp.npz")
        np.savez(tmp, **data)
        tmp.replace(path)
    with np.load(path, allow_pickle=False) as f:
        for k, v in data.items():
            np.testing.assert_array_equal(f[k], v)
    return n


def produce(pool, bank):
    _, groups = plan(bank)
    parts = list(
        pool.map(one, [(bank, arm, s) for arm, ids in groups.items() for s in ids])
    )
    return merge(bank, parts)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("banks", nargs="*")
    args.add_argument("--workers", type=int, default=2, choices=(1, 2, 3, 4))
    args.add_argument("--wait", action="store_true")
    opt = args.parse_args()
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    OUT.mkdir(parents=True, exist_ok=True)
    start = monotonic()
    with ProcessPoolExecutor(opt.workers, initializer=src.sim.pool_init) as pool:
        for bank in opt.banks or BANKS:
            assert bank in BANKS
            path, _ = plan(bank)
            while not (path / "ready.json").exists():
                if not opt.wait:
                    raise FileNotFoundError(path / "ready.json")
                sleep(10)
            n = produce(pool, bank)
            print(bank, n, round(monotonic() - start, 2), flush=True)


if __name__ == "__main__":
    main()
