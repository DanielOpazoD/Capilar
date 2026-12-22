"""Preparar entradas de las 48.096 tomas anteriores, sin consultar las redes nuevas."""

import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "Ciclos318"
CACHE = ROOT.parents[1] / "build/ciclos324/archivo"
BEFORE = ROOT.parents[1] / "build/ciclos318"
NEW = ("examen", "confirmacion", "frontera")


def baseline():
    from informe323 import parse

    by = {}
    with (OLD / "Tomas323.csv").open() as f:
        for row in csv.DictReader(f):
            r = parse(row)
            by.setdefault(r["serie"], []).append(r)
    assert len(by) == 69 and sum(map(len, by.values())) == 48096
    return by


def save(name, rows):
    from extraer314 import historical

    from senal326 import optical

    if name.startswith("copias"):
        from evaluar311 import load_probes

        index = {}
        batches = []
        n = 0
        for mode, files, mapping, a, _ in load_probes(
            "copias" if name == "copias311" else name
        ):
            batches.append(optical(a))
            for p in files:
                index[(p.stem.split("-")[0], mode)] = (
                    n + mapping[p] if p in mapping else -1
                )
            n += len(mapping)
        a = {k: np.concatenate([b[k] for b in batches]) for k in batches[0]}
        ids = [index[(r["key"], r["arm"])] for r in rows]
    else:
        if name in NEW or name.endswith("317"):
            folder = BEFORE if name in NEW else BEFORE.parent / "ciclos312"
            path = (
                folder / "lectura" / name.removesuffix("317") / "entradas/Aestres.npz"
            )
            with np.load(path, allow_pickle=False) as f:
                a = optical(f)
        else:
            a, _, path = historical(name)
            a = optical(a)
        src = json.loads(path.with_suffix(".json").read_text())
        ids = []
        for r, old in zip(rows, src, strict=True):
            assert (
                r["key"] == old["key"]
                and int(r["seed"]) == int(old["seed"])
                and r["T"] == old["T"]
            )
            ids.append(old["index"] if old["index"] is not None else -1)
    assert sorted(i for i in ids if i >= 0) == list(range(len(a["profile"])))
    for i, r in zip(ids, rows, strict=True):
        assert bool(r["244"]) == (i >= 0 and bool(a["admitted"][i]))
        if r["244"]:
            assert abs(r["244"]["t90"] - a["t"][i]) < 1e-5
    path = CACHE / (name + ".npz")
    temp = path.with_suffix(".partial.npz")
    np.savez(temp, indices=np.array(ids), keys=np.array([r["key"] for r in rows]), **a)
    temp.replace(path)


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    for j, (name, rows) in enumerate(baseline().items(), 1):
        if not (CACHE / (name + ".npz")).exists():
            save(name, rows)
        print(j, name, len(rows), flush=True)
