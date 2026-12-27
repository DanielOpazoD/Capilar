"""Congelar los perfiles de desarrollo y de comparación por huella de archivo."""

import csv
import json
import sys

import numpy as np
from banco360 import SETS as PREV
from desarrollo361 import STAGES
from lector364 import verify
from preparar355 import combine, digest, raw, ready
from tejido343 import load

from banco366 import HERE, OLD, SETS, B

PRIOR = HERE.parent / "Ciclos360"
OLDNAMES = ["Previo", "Examen", "Replica", "Factor", "Estres"]
NEWNAMES = ["examen", "replica", "estres"]


def oldrows(tag):
    with (PRIOR / (tag + "364.csv")).open() as file:
        return list(csv.DictReader(file))


def sources(tag):
    if tag in STAGES:
        return (
            OLD.parent
            / "ciclos354"
            / ("reserva" if tag in ("Control", "Transferencia") else "")
        )
    return B if tag in NEWNAMES else OLD


def rows(tag):
    if tag in ("Adicional", "Regresion"):
        return [
            dict(
                r,
                T=float(r["T"]) if r["T"] else None,
                seed=int(r["seed"]),
                start=float(r["start"]),
            )
            for r in oldrows("Previo")
            if r["bank"] == tag
        ]
    if tag in STAGES:
        seeds = sorted({int(r["seed"]) for r in oldrows("Previo") if r["bank"] == tag})
    else:
        seeds = SETS[tag] if tag in NEWNAMES else PREV[tag.removeprefix("old").lower()]
    result = []
    for seed in seeds:
        path = sources(tag) / "meta" / f"{seed}.json"
        ready(path)
        result += json.loads(path.read_text())
    return result


def pathof(tag):
    return (
        OLD.parent / "ciclos354" / (STAGES[tag] + ".npz")
        if tag in STAGES
        else B / ("perfil_" + tag + ".npz")
    )


def cache(tag):
    if pathof(tag).is_file():
        return
    rr = rows(tag)
    x = []
    for r in rr:
        p = sources(tag) / "fotos" / (r["key"] + ".json")
        ready(p)
        a = load(p, r["sha"])
        x.append(raw(a) if a else None)
    path = pathof(tag)
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, proof=digest(rr), **combine(x))
    tmp.replace(path)


def get(tag):
    rr = rows(tag)
    with np.load(pathof(tag), allow_pickle=False) as f:
        assert f["proof"].item() == digest(rr), tag
        return rr, {k: f[k] for k in f if k != "proof"}


TAGS = list(STAGES) + ["old" + n for n in OLDNAMES[1:]]
if __name__ == "__main__":
    verify()
    for tag in sys.argv[1:] or TAGS:
        cache(tag)
        rr, z = get(tag)
        print(tag, len(rr), int(z["valid"].sum()), flush=True)


def cache_dir(tag):
    # Examen y examen se confunden en APFS. Las rutas no dependen de mayúsculas.
    if tag in STAGES and tag in ("Examen", "Replica"):
        root = B / "aprendidos"
    elif tag in ("examen", "replica"):
        root = B / "prueba"
    else:
        root = B
    return root
