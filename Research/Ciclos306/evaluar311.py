"""Leer cada toma sin desenlace. Incorporar etiquetas solo después de ejecutar ambos motores."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
from sello310 import verify

from archivo311 import CACHE, DEST, NEW, OLD, RECENT, cached, inputs_for
from lector310 import batch, missing

PREV = CACHE.parent / "ciclos300/resultados"


def read(path):
    return json.loads(path.read_text())


def save(name, rows):
    verify()
    dest = DEST / (name + ".json")
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(rows, allow_nan=False, ensure_ascii=False, separators=(",", ":"))
        + "\n"
    )
    tmp.replace(dest)
    return name, len(rows)


def run(k):
    import lector304

    torch.set_num_threads(1)
    verify()
    a, raw, path = inputs_for(k)
    import archivo305

    legacy = archivo305.cached(k, a, raw) if k in archivo305.OLD else None
    results = batch(
        a,
        raw,
        cached(k, a, raw) if k in OLD else None,
        diagnostics=k in NEW,
        legacy=legacy,
    )
    if k in NEW:
        other = lector304.batch(a, raw)
        meta = {r["key"]: r for r in read(path.parents[1] / "banco/estres/reto.json")}
    else:
        prev = k.removesuffix("305") if k in RECENT else k
        lookup = {r["key"]: r for r in read(PREV / (prev + ".json"))}
    rows = read(path.with_suffix(".json"))
    seen = []
    for r in rows:
        i = r.pop("index")
        result = results[i] if i is not None else missing()
        if i is not None:
            seen.append(i)
        assert bool(result["244"]) == bool(r["244"])
        if r["244"]:
            assert abs(r["244"]["t90"] - result["244"]["t90"]) < 1e-5
        if k in NEW:
            m = meta[r["key"]]
            assert m["seed"] == r["seed"] and m["T"] == r["T"] and m["exposure81"] == 1
            r.update(
                arm=m["arm90"],
                camera=m["camera81"],
                glove=m["glove"],
                ceiling=m["ceiling"],
            )
            r["304"] = other[i]["304"] if i is not None else None
        else:
            prior = lookup[r["key"]]
            assert prior["T"] == r["T"] and prior["seed"] == r["seed"]
            r["304"] = prior["304"]
        r.update(result)
    assert sorted(seen) == list(range(len(results)))
    return save(k, rows)


def load_probes(series):
    from mecanica307 import MODES

    if series == "copias":
        modes = MODES
        folder = CACHE / "mecanica"
    elif series == "copias299":
        modes = ("neutral", "moving", "placebo", "local", "ramp")
        folder = CACHE.parent / "ciclos294/optica"
    elif series == "copias305":
        modes = ("neutral", "warm", "cool", "spot")
        folder = CACHE.parent / "ciclos300/optica"
    else:
        raise ValueError(series)
    for mode in modes:
        files = sorted(folder.glob("*-" + mode + ".npz"))
        assert len(files) == (48 if series == "copias" else 96)
        positions = {}
        chunks = []
        for path in files:
            with np.load(path, allow_pickle=False) as z:
                if z.files:
                    positions[path] = len(chunks)
                    chunks.append(dict(z))
        a = {key: np.concatenate([d[key] for d in chunks]) for key in chunks[0]}
        raw = a.pop("raw")
        yield mode, files, positions, a, raw


def probes(series):
    import lector304

    verify()
    torch.set_num_threads(1)
    rows = []
    for mode, files, index, a, raw in load_probes(series):
        results = batch(a, raw, diagnostics=True)
        if series == "copias":
            other = lector304.batch(a, raw)
            originals = {
                r["key"]: r for name in NEW[:2] for r in read(DEST / (name + ".json"))
            }
        else:
            name = series.removesuffix("305")
            originals = {
                r["key"]: r for r in read(PREV / (name + ".json")) if r["arm"] == mode
            }
        for path in files:
            key = path.stem.split("-")[0]
            source = originals[key]
            i = index.get(path)
            result = results[i] if i is not None else missing()
            if series == "copias":
                assert source["arm"] == "limpio"
                result["304"] = other[i]["304"] if i is not None else None
                result["original"] = source["310"]
            else:
                assert bool(result["244"]) == bool(source["244"])
                result["304"] = source["304"]
            rows.append(
                dict(
                    key=key,
                    seed=source["seed"],
                    T=source["T"],
                    arm=mode,
                    start=source["start"],
                    bank="copias",
                    contrast=source.get("contrast"),
                    **result,
                )
            )
    return save(series, rows)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    DEST.mkdir(exist_ok=True)
    names = sys.argv[1:]
    if names == ["archivo"]:
        names = OLD
    if names[0].startswith("copias"):
        for k in names:
            print(*probes(k), flush=True)
    else:
        with ProcessPoolExecutor(min(2, len(names))) as pool:
            for msg in pool.map(run, names):
                print(*msg, flush=True)
