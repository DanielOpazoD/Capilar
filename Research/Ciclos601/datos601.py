"""Nuevas familias de prueba y ajuste, sin tocar las matrices ni los pesos históricos."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from banco596 import spatial
from desafio594 import family as alternate
from dominio596 import family as camera
from fisica590 import family as optical
from profesor596 import active

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos601"
BLOCKS = {
    "desarrollo": (6050000, 2048),
    "calibracion": (6054000, 1024),
    "examen": (6060000, 1536),
    "dificil": (6063000, 960),
    "alterno": (6066000, 320),
}


def build(item):
    seed, block = item
    rng = np.random.default_rng([596, seed])
    gen = camera if rng.random() < 0.56 else optical
    hard = rng.random() < 0.30 or block == "dificil"
    fam = alternate(seed) if block == "alterno" else gen(seed, shift=hard)
    rows = []
    for i, (key, d, path, *_) in enumerate(fam):
        assert (key == "llega") == bool(d)
        assert (np.any(path) > 0) == (
            key in ("llega", "detenida", "mixta", "pendiente")
        )
        assert (path[80] >= 0.9) == (i == 0)
        if i not in (0, 7):
            assert path.max() < 0.90
        # La referencia posterior a 8 s solo se usa para auditar anticipaciones.
        later = (
            float(np.interp(0.9, path, np.arange(101) * 0.1))
            if i == 7 and path[-1] >= 0.9
            else None
        )
        rows.append(
            {
                "id": f"{seed}.{i}",
                "grupo": seed,
                "caso": key,
                "verdad": float(d) if d else None,
                "tardio": later,
            }
        )
    x = np.stack([spatial(*row[3:6]) for row in fam])
    if block == "alterno":
        assert np.array_equal(x[0], x[3])
        return rows, x, None, None
    return rows, x, *active(seed, fam)


def generate(block):
    seed, size = BLOCKS[block]
    with ProcessPoolExecutor(5) as pool:
        results = list(
            pool.map(build, ((s, block) for s in range(seed, seed + size)), chunksize=8)
        )
    rows, x, l, b = zip(*results, strict=True)
    inputs = {"x": np.concatenate(x)}
    if block != "alterno":
        inputs.update(light=np.concatenate(l), bright=np.concatenate(b))
    inputs_file = WORK / f"{block}_entrada.npz"
    np.savez(inputs_file, **inputs)
    (WORK / f"{block}.json").write_text(
        json.dumps([r for fam in rows for r in fam], allow_nan=False)
    )
    print(block, size * 8, flush=True)


def infer(block):
    from fisica598 import optics
    from inferir597 import ensembles
    from maestro597 import teach

    # No se abre el archivo de objetivos durante la inferencia.
    with np.load(WORK / f"{block}_entrada.npz", allow_pickle=False) as f:
        x = f["x"]
        physical = optics(x)
        np.savez(WORK / f"{block}_fis.npz", **physical)
        np.save(WORK / f"{block}_redes.npy", ensembles(x))
        if "light" in f:
            l, b = f["light"], f["bright"]
            z = np.concatenate(
                [
                    teach(l[i : i + 1536], b[i : i + 1536])
                    for i in range(0, len(l), 1536)
                ]
            )
            assert np.isfinite(z).all()
            np.save(WORK / f"{block}_588b.npy", z)
    print(block, "inferido", flush=True)


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:]:
        assert name in BLOCKS
        {"generar": generate, "inferir": infer}[sys.argv[1]](name)
