"""Perfiles de aprendizaje sin claves ni datos de cámara en el archivo de nube."""

import json
import time
from pathlib import Path

import numpy as np
from banco81 import compact

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build/r82"
TRAIN = tuple(range(3680001, 3680021)) + tuple(range(3680046, 3680066))
CAL = tuple(s for s in range(3680001, 3680091) if s not in TRAIN)


def expand(x, y, seed):
    """Intervención en perfiles antiguos. Las últimas cuatro posiciones son derivadas."""
    rng = np.random.default_rng(seed)
    times = 0.5 + 0.25 * np.arange(38)
    groups = len(x) // 6
    idx = [0, 1, 2, 3, 4, 5, 0, 2, 3, 3]
    a = x.reshape(groups, 6, 39, 15, 4)[:, idx].astype("f")
    b = y.reshape(groups, 6, 3)[:, idx].copy()
    for j, src in [(6, 0), (7, 2), (8, 2), (9, 2)]:
        ref = a[:, src]
        # Dirección cromática inicial medida respecto de la falange.
        raw = ref[:, 1:4, :, :3] - ref[:, :1, :, :3]
        d = np.median(raw[:, :, :13] - raw[:, :, 14:], axis=1).clip(-45, 45)
        delay = b[:, src, 2] + (0.0 if j < 8 else rng.uniform(-1.2, 0.3, groups))
        tau = rng.uniform(0.4, 2.3, groups)
        z = np.maximum(0, (times[None, :] - delay[:, None]) / tau[:, None])
        envelope = z * z * np.exp(2 * (1 - z))
        if j == 8:
            hotspot = rng.uniform(0.1, 1, (groups, 13, 1))
            prod = hotspot * rng.uniform(3, 24, (groups, 1, 1))
        else:
            prod = -d * rng.uniform(0.035, 0.18 if j < 8 else 0.42, (groups, 1, 1))
        block = a[:, j, 1:, :13, :3]
        block[:] = np.clip(block + prod[:, None] * envelope[:, :, None, None], 0, 255)
    return a.reshape(-1, 39, 15, 4).astype("e"), b.reshape(-1, 3)


def fresh():
    a, b = [], []
    for s in TRAIN:
        f = HOME / f"ajuste/{s}.json"
        while not f.exists():
            time.sleep(1)
        rows = json.loads(f.read_text())
        for j, r in enumerate(rows):
            assert r["seed"] == s and r["index82"] == j
            name = HOME / "raw" / (r["key"] + ".npz")
            while not name.is_file():
                time.sleep(1)
            with np.load(name) as d:
                assert d["digest"].item() == r["sha"]
                ok = d["x"].size > 0
                a.append(compact(d["x"]) if ok else np.zeros((39, 15, 4), "e"))
                b.append(
                    [
                        ok,
                        bool(r["T"]),
                        r["T"] + r["start"] - float(d["start"])
                        if ok and r["T"]
                        else 0.0,
                    ]
                )
        print(s, len(a), flush=True)
    return np.stack(a), np.array(b, "f")


if __name__ == "__main__":
    result = {}
    with np.load(HOME.parent / "r81/banco81.npz") as old:
        for j, g in enumerate(["entrena", "verifica"]):
            a, b = expand(old[g + "_x"], old[g + "_label"], 8232 + j)
            if not j:
                u, v = fresh()
                a, b = np.concatenate((a, u)), np.concatenate((b, v))
            result[g + "_x"], result[g + "_label"] = a, b
    np.savez_compressed(HOME / "tmp82.npz", **result)
    (HOME / "tmp82.npz").replace(HOME / "banco82.npz")
