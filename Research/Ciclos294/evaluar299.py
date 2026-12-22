"""No abrir la tabla de fechas e identidades antes de ejecutar el lector."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
from lector298 import batch, missing
from reticula282 import ARCHIVE, EXTRA, TRIAL, matrix, raw
from rutas282 import BUILD, read
from sello298 import ROOT, verify

NEW = ("examen", "confirmacion", "frontera")
PREVIOUS = ("examen293", "confirmacion293")
OLD = ARCHIVE + TRIAL + [EXTRA] + list(PREVIOUS)
DEST = BUILD / "ciclos294/resultados"


def inputs_for(k):
    if k in NEW or k in PREVIOUS:
        prev = k in PREVIOUS
        home = (
            BUILD
            / ("ciclos288" if prev else "ciclos294")
            / "lectura"
            / k.removesuffix("293")
        )
        path = home / "entradas/Aestres.npz"
        video = np.load(home / "raw/Aestres.npy", mmap_mode="r")
    else:
        assert k in OLD
        path = matrix(k) / (k + ".npz")
        video = raw(k)
    with np.load(path, allow_pickle=False) as f:
        a = {
            key: f[key]
            for key in f.files
            if key not in ("target", "g", "negativeStop", "stable")
        }
    return a, video, path


def save(k, rows):
    verify()
    target = DEST / (k + ".json")
    tmp = target.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(rows, allow_nan=False, ensure_ascii=False, separators=(",", ":"))
        + "\n"
    )
    tmp.replace(target)
    return k, len(rows)


def run(k):
    torch.set_num_threads(1)
    verify()
    a, video, source = inputs_for(k)
    results = batch(a, video)
    if k in NEW:
        import lector292

        other = lector292.batch(a, video)
        meta = {r["key"]: r for r in read(source.parents[1] / "banco/estres/reto.json")}
    rows = read(source.with_suffix(".json"))
    seen = []
    for r in rows:
        i = r.pop("index")
        result = results[i] if i is not None else missing()
        if i is not None:
            seen.append(i)
        assert bool(r["244"]) == bool(result["244"]), (k, i)
        if r["244"]:
            assert abs(r["244"]["t90"] - result["244"]["t90"]) < 1e-5, (k, i)
        if k in NEW:
            m = meta[r["key"]]
            assert m["T"] == r["T"] and m["seed"] == r["seed"] and m["exposure81"] == 1
            r.update(
                glove=m["glove"],
                arm=m["arm90"],
                camera=m["camera81"],
                ceiling=m["ceiling"],
                sha=m["sha"],
                **{"292": other[i]["292"] if i is not None else None},
            )
        r.update(result)
    assert sorted(seen) == list(range(len(results)))
    return save(k, rows)


def probes():
    from optica299 import DEST as CACHE

    torch.set_num_threads(1)
    verify()
    out = []
    prior = {
        (r["key"], r["arm"]): r for r in read(ROOT.parent / "Ciclos288/Luz293.json")
    }
    for mode in ("local", "ramp", "neutral", "moving", "placebo"):
        files = sorted(CACHE.glob("*-" + mode + ".npz"))
        assert len(files) == 96
        lookup = {}
        records = []
        for f in files:
            with np.load(f, allow_pickle=False) as z:
                if z.files:
                    lookup[f] = len(records)
                    records.append(dict(z))
        a = {k: np.concatenate([r[k] for r in records]) for k in records[0]}
        results = batch(a, a.pop("raw"))
        fresh = mode in ("moving", "placebo")
        source = read(DEST / ("examen.json" if fresh else "Restres.json"))
        labels = {r["key"]: r for r in source}
        for f in files:
            key = f.stem.split("-")[0]
            original = labels[key]
            result = results[lookup[f]] if f in lookup else missing()
            if not fresh:
                assert bool(prior[key, mode]["244"]) == bool(result["244"])
            out.append(
                dict(
                    key=key,
                    seed=original["seed"],
                    bank=original["bank"],
                    arm=mode,
                    T=original["T"],
                    start=original["start"],
                    original=original["298"],
                    **result,
                )
            )
    return save("copias", out)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    DEST.mkdir(exist_ok=True)
    if sys.argv[1] == "copias":
        print(*probes())
    else:
        names = OLD if sys.argv[1] == "archivo" else sys.argv[1:]
        with ProcessPoolExecutor(min(len(names), 3)) as pool:
            for result in pool.map(run, names):
                print(*result, flush=True)
