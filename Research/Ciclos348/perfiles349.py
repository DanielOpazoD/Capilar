"""Precalcular entradas, sin mostrar etiquetas ni permitir consulta entre pares en inferencia."""

import sys
import time
from hashlib import sha256

import numpy as np
from evaluar346 import read
from tejido343 import realign

from banco348 import SETS, B, records
from forma349 import inputs

OLD = B.parent / "ciclos342"
ARCHIVE = {
    "desarrollo": "Archivo346.csv",
    "regresion": "Examen346.csv",
    "adicional": "Replica346.csv",
}


def group(tag):
    return read(ARCHIVE[tag]) if tag in ARCHIVE else records(tag)


def attach(rows, z):
    assert len(rows) % 7 == 0
    delta = z["start"] - np.array([r["start"] for r in rows])
    return {
        "truth": np.array([r["T"] or -1 for r in rows], float),
        "target": np.stack(
            [realign(r["latent"], d) for r, d in zip(rows, delta, strict=True)]
        ),
    }


def digest(rows):
    return sha256("".join(r["sha"] for r in rows).encode()).hexdigest()


def ready(tag, path):
    for _ in range(1800):
        if path.is_file():
            return
        time.sleep(2)
    raise TimeoutError((tag, path))


def write(tag):
    if tag in SETS:
        for seed in SETS[tag]:
            ready(tag, B / f"meta/{seed}.json")
    rows = group(tag)
    data = []
    folder = (OLD if tag in ARCHIVE else B) / "fotos"
    for i in range(0, len(rows), 70):
        rr = rows[i : i + 70]
        for r in rr:
            ready(tag, folder / (r["key"] + ".json"))
        data.append(inputs(rr, folder))
    z = {k: np.concatenate([d[k] for d in data]) for k in data[0]}
    if tag in ("ajuste", "cal"):
        z.update(attach(rows, z))
    path = B / (tag + ".npz")
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, **z, proof=digest(rows))
    tmp.replace(path)
    print(tag, len(rows), int(z["valid"].sum()), flush=True)


def features(tag):
    rows = group(tag)
    with np.load(B / (tag + ".npz"), allow_pickle=False) as f:
        assert f["proof"].item() == digest(rows)
        d = {k: f[k] for k in f.files if k not in ("truth", "target", "proof")}
    return rows, d


if __name__ == "__main__":
    for name in sys.argv[1:]:
        write(name)
