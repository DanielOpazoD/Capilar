"""Prepara matrices de desarrollo. La verdad permanece separada de las entradas."""

import json
import sys
import time
from hashlib import sha256

import numpy as np

from campos552 import HERE, ROOT, SETS, WORK, bank
from nivel552 import N, T, average, regional, trace


def full(s):
    # Regla fija por diseño, sin depender de tiempos, etiquetas ni orden de generación.
    return s < 31074001 or s % 4 == 1 or s >= 31095001


def original(s):
    return (ROOT / "huella545" if s < 31092001 else bank(s).parent) / f"data/{s}.npz"


def read(s):
    if full(s):
        with np.load(WORK / "camara" / f"{s}.npz") as f:
            return f["x"], f["raw"], f["desc"], json.loads(str(f["meta"]))
    with np.load(original(s)) as f:

        def extend(a):
            return np.pad(a[:, :66], [(0, 0), (0, 39)] + [(0, 0)] * (a.ndim - 2))

        return extend(f["x"]), extend(f["raw"]), f["desc"], json.loads(str(f["meta"]))


def times(s):
    g = np.random.default_rng([s, 528])
    return int(g.integers(34, 57)) / 30, int(g.integers(51, 67)) / 30


def prepare(s):
    dst = WORK / "mapas" / f"{s}.npz"
    if dst.exists():
        return
    x, r, d, m = read(s)
    z, ab = trace(x, r, d)
    assert len(x) == 9
    extra = [
        {
            k: v
            for k, v in a.items()
            if k
            in ("onset", "quality", "center", "rad", "confidence", "second", "veto")
        }
        for a in m
    ]
    tmp = dst.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez(f, z=z, ab=ab, m=json.dumps(extra))
    tmp.replace(dst)


def prepared(s):
    with np.load(WORK / "mapas" / f"{s}.npz", allow_pickle=False) as f:
        return f["z"], f["ab"], json.loads(str(f["m"]))


def labels(s, z, m):
    assert s in SETS["entrena"] + SETS["verifica"]
    rows = json.loads((bank(s) / f"meta/{s}.json").read_text())
    pre = times(s)[0]
    target = []
    for i, row in enumerate(rows):
        assert row["seed"] == s
        u = T + m[i]["onset"] - pre
        tissue = np.interp(u, np.arange(301) / 30, row["recovery"] or [0.0] * 301)
        hit = u + 1e-6 >= (row["T"] or 20)
        event = float(row["case"] != "nula")
        target.append(np.r_[event, row["T"] or 0, tissue, hit])
    # Objetivo óptico medido independientemente entre 9 y 10 s en las tomas completas.
    # Variación futura de 0,4 s solo donde se ve, nunca sustituir lo que falta por un cero real.
    c, w = regional(z)
    late = np.where(w[:, -6:] > 0.0, w[:, -6:], 0)
    level = (c[:, -6:] * late).sum(1) / late.sum(1).clip(0.01)
    support = (late > 0).sum(1) >= 4
    h = np.searchsorted(T + 1e-6, T + 0.40)
    k = np.minimum(h, N - 1)
    valid = (h < N) & (z[:, k, -1] > 0)
    change = average(z)[:, k] - average(z)
    return np.column_stack([target, level, support, change, valid]).astype("f")


def package():
    save = {}
    for k in ("entrena", "verifica"):
        values = []
        for s in SETS[k]:
            z, _, m = prepared(s)
            values.append((z, labels(s, z, m)))
        for name, arr in zip(("x", "label"), zip(*values)):
            save[k + "_" + name] = np.concatenate(arr)
    p = WORK / "nube/banco556.npz"
    np.savez_compressed(p, **save)
    card = dict(
        seeds={k: SETS[k] for k in ("entrena", "verifica")},
        shapes={k: v.shape for k, v in save.items()},
        input=sha256(p.read_bytes()).hexdigest(),
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in save.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["shapes"], card["input"])


if __name__ == "__main__":
    (WORK / "mapas").mkdir(exist_ok=True)
    if sys.argv[1] == "nube":
        package()
    else:
        for group in sys.argv[1:]:
            seeds = SETS[group]
            for i, s in enumerate(sorted(seeds, key=full)):
                if full(s):
                    for _ in range(600):
                        if (WORK / "camara" / f"{s}.npz").exists():
                            break
                        time.sleep(3)
                prepare(s)
                if i % 12 == 0:
                    print(group, i, s, flush=True)
