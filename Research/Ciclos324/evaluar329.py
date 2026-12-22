"""Comparación ciega por toma con lectores y pesos congelados."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np

from archivo329 import CACHE, NEW, baseline
from entradas329 import BUILD, FRESH, fresh, init
from lector328 import batch, complete, missing
from sello328 import verify
from senal326 import optical

RESULTS = BUILD / "resultados"


def read(path):
    return json.loads(path.read_text())


def associate(rows, records):
    used = []
    for r in rows:
        i = r.pop("index")
        z = records[i] if i is not None else missing()
        if i is not None:
            used.append(i)
        assert bool(z["244"]) == bool(r["244"])
        if r["244"]:
            assert abs(z["244"]["t90"] - r["244"]["t90"]) < 1e-5
        r.update(z)
    assert sorted(used) == list(range(len(records)))
    return rows


def current(name):
    a, paths, raw, rows = fresh(name)
    results = batch(a, raw, paths, cache=True)
    metadata = {m["key"]: m for m in read(BUILD / name / "reto.json")}
    for r in rows:
        m = metadata[r["key"]]
        assert m["seed"] == r["seed"] and m["T"] == r["T"] and m["exposure81"] == 1
        r.update(
            arm=m["arm90"],
            camera=m["camera81"],
            glove=m["glove"],
            ceiling=m["ceiling"],
            moment=m["schedule90"]["cameraStart"],
            crf=m["crf"],
        )
    return associate(rows, results)


def cached(a, rows):
    prior = [None] * len(a["profile"])
    for r in rows:
        i = r["index"]
        if i is not None:
            assert prior[i] is None
            prior[i] = {k: r[k] for k in ("244", "316")}
        else:
            assert not r["244"] and not r["316"]
    assert all(prior)
    return associate(rows, complete(a, prior))


@lru_cache(None)
def history():
    return baseline()


def archive():
    return [n + "323" if n in NEW else n for n in history()]


def historical(name):
    key = name[:-3] if name in [n + "323" for n in NEW] else name
    with np.load(CACHE / (key + ".npz"), allow_pickle=False) as f:
        a = optical(f)
        rows = []
        for r, k, i in zip(history()[key], f["keys"], f["indices"], strict=True):
            assert r["key"] == k
            rows.append(dict(r, index=int(i) if i >= 0 else None))
    return cached(a, rows)


def codecs():
    f = BUILD / "codec/entradas/Aestres.npz"
    with np.load(f, allow_pickle=False) as source:
        a = optical(source)
    rows = read(f.with_suffix(".json"))
    assert len(rows) == len({r["key"] for r in rows}) == 768
    return cached(a, rows)


def run(k):
    rows = current(k) if k in FRESH else codecs() if k == "codec" else historical(k)
    path = RESULTS / (k + ".json")
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(rows, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n"
    )
    temp.replace(path)
    print(k, len(rows), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    verify()
    init()
    RESULTS.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:]:
        if name == "archivo":
            with ProcessPoolExecutor(7, initializer=init) as pool:
                list(pool.map(run, archive()))
        else:
            run(name)
    verify()
