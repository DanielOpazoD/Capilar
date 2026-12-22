"""Evaluación ciega del lector 316. Reutiliza predicciones 244 y 310 verificadas en 311."""

import json
import sys

import numpy as np

from extraer314 import (
    CACHE,
    COPIES,
    FRESH,
    TRACKS,
    archive,
    historical,
    init,
    sources,
    want,
)
from lector316 import PREVIOUS, batch, missing
from sello316 import verify

RESULTS = CACHE / "resultados"
LAST = CACHE.parent / "ciclos306/resultados"


def read(p):
    return json.loads(p.read_text())


def prior(row):
    return {k: row.get(k) for k in PREVIOUS}


def evaluate(name):
    a, paths = sources(name)
    if name in FRESH:
        home = CACHE / "lectura" / name
        path = home / "entradas/Aestres.json"
        raw = np.load(home / "raw/Aestres.npy", mmap_mode="r")
        observed = batch(a, raw, paths, cache=True)
        metadata = {r["key"]: r for r in read(CACHE / name / "reto.json")}
    else:
        _, raw, path = historical(name)
        path = path.with_suffix(".json")
        mapping = {
            r["key"]: r for r in read(LAST / (name.removesuffix("311") + ".json"))
        }
        prev = [None] * len(paths)
        for r in read(path):
            if r["index"] is not None:
                prev[r["index"]] = prior(mapping[r["key"]])
        observed = batch(a, raw, paths, prev, cache=True)
    rows = read(path)
    indices = []
    for r in rows:
        i = r.pop("index")
        if i is not None:
            indices.append(i)
        z = observed[i] if i is not None else missing()
        assert bool(z["244"]) == bool(r["244"])
        if r["244"]:
            assert abs(z["244"]["t90"] - r["244"]["t90"]) < 1e-5
        r.update(z)
        if name in FRESH:
            m = metadata[r["key"]]
            assert m["seed"] == r["seed"] and m["T"] == r["T"] and m["exposure81"] == 1
            r.update(
                arm=m["arm90"],
                camera=m["camera81"],
                glove=m["glove"],
                ceiling=m["ceiling"],
                moment=m["schedule90"]["cameraStart"],
            )
        else:
            old = mapping[r["key"]]
            assert (
                old["seed"] == r["seed"]
                and old["T"] == r["T"]
                and old["310"] == r["310"]
            )
            for field in ["arm", "glove", "camera", "ceiling"]:
                r[field] = old.get(field)
    assert sorted(indices) == list(range(len(observed)))
    return rows


def copies(name):
    from evaluar311 import load_probes

    from copias317 import path_for

    oldname = "copias" if name == "copias311" else name
    rows = read(LAST / (oldname + ".json"))
    table = {(r["key"], r["arm"]): r for r in rows}
    assert len(table) == len(rows)
    seen = set()
    for mode, files, index, a, raw in load_probes(oldname):
        ordered = sorted(index, key=lambda p: index[p])
        keys = [p.stem.split("-")[0] for p in ordered]
        paths = [path_for(name, key, mode) for key in keys]
        needed = want(a)
        assert all(paths[i].is_file() for i in np.flatnonzero(needed))
        prev = [prior(table[key, mode]) for key in keys]
        observed = batch(a, raw, paths, prev, cache=True)
        for path in files:
            identity = (path.stem.split("-")[0], mode)
            r = table[identity]
            z = observed[index[path]] if path in index else missing()
            assert r["244"] == z["244"] and r["310"] == z["310"]
            table[identity] = {
                k: r.get(k)
                for k in ["key", "seed", "T", "arm", "start", "bank", "contrast"]
            } | z
            seen.add(identity)
    assert set(table) == seen
    return list(table.values())


def run(k):
    verify()
    rows = copies(k) if k in COPIES else evaluate(k)
    verify()
    dest = RESULTS / (k + ".json")
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(rows, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n"
    )
    tmp.replace(dest)
    print(k, len(rows), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    init()
    TRACKS.mkdir(exist_ok=True, parents=True)
    RESULTS.mkdir(exist_ok=True)
    for arg in sys.argv[1:]:
        for k in (
            archive() if arg == "archivo" else COPIES if arg == "copias" else [arg]
        ):
            run(k)
