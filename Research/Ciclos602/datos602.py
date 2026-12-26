"""Bancos separados por familia. Los datos del profesor se reservan para comparar sensores."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from desafio594 import family as alternate
from dominio596 import family as camera
from fisica590 import family as optical

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos602"
BLOCKS = {
    "aprende": (6080000, 5120),
    "valida": (6086000, 768),
    "ajusta": (6087000, 1024),
    "principal": (6090000, 2048),
    "dificil": (6093000, 1024),
    "alterno": (6095000, 512),
    "transferencia": (6096000, 768),
    "replica": (6098000, 1024),
}
PAIRED = ("principal", "dificil", "replica")


def family(name, s):
    rng = np.random.default_rng([602, s])
    c = rng.random() < 0.56
    shift = rng.random() < 0.33 or name == "dificil"
    if name in ("transferencia", "otrasLuces"):
        from transferencia602 import family as independent

        return independent(s)
    if name in ("alterno", "copias") or (
        name in ("aprende", "valida", "ajusta") and rng.random() < 0.1
    ):
        return alternate(s)
    return (camera if c else optical)(s, shift=shift)


def generate(item):
    name, seed = item
    fam = family(name, seed)
    rows = []
    for i, (k, d, path, *_) in enumerate(fam):
        assert (d > 0) == (k == "llega") == bool(path[80] >= 0.90)
        assert len(path) == 101 and np.isfinite(path).all()
        assert i in (0, 7) or path.max() < 0.90
        rows.append(
            {
                "id": f"{seed}.{i}",
                "grupo": seed,
                "caso": k,
                "verdad": float(d) if d else None,
                "tardio": float(np.interp(0.90, path, np.arange(101) / 10))
                if k == "pendiente" and path[-1] >= 0.90
                else None,
            }
        )
    out = {
        k: np.stack([r[j] for r in fam]).astype("f")
        for j, k in enumerate(["z", "q", "pos"], 3)
    }
    if name in PAIRED or name == "nueva":
        from profesor596 import active

        out["light"], out["bright"] = active(seed, fam)
    return rows, out


def generate_all(name):
    root = WORK / name
    root.mkdir(parents=True, exist_ok=True)
    start, n = BLOCKS[name]
    rows = []
    with ProcessPoolExecutor(6) as pool:
        for j in range(0, n, 128):
            data = list(
                pool.map(
                    generate,
                    [(name, s) for s in range(start + j, start + j + 128)],
                    chunksize=4,
                )
            )
            rows.extend(r for batch, _ in data for r in batch)
            np.savez(
                root / f"raw{j:05}.npz",
                **{k: np.concatenate([b[k] for _, b in data]) for k in data[0][1]},
            )
            if j % 512 == 0:
                print(name, j, flush=True)
    assert len(rows) == n * 8
    (WORK / f"{name}.json").write_text(json.dumps(rows, allow_nan=False))
    print(name, len(rows), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        generate_all(name)
