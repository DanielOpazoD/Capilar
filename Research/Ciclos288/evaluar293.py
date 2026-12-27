"""Las marcas del simulador se abren después de ejecutar el lector sobre la matriz."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
from metricas287 import ROOT as HISTORY
from metricas287 import read
from reticula282 import ARCHIVE, EXTRA, TRIAL, matrix, raw
from rutas282 import BUILD

from lector292 import batch
from sello292 import ROOT, verify

NEW = ("examen", "confirmacion")
OLD = ARCHIVE + TRIAL + [EXTRA]
CACHE = BUILD / "ciclos288/lectura"
DEST = ROOT / "lecturas"


def run(k):
    torch.set_num_threads(1)
    verify()
    dest = DEST / (k + ".json")
    if dest.exists():
        return k, len(read(dest))
    if k in NEW:
        src = CACHE / k / "entradas/Aestres.npz"
        video = np.load(CACHE / k / "raw/Aestres.npy", mmap_mode="r")
    else:
        assert k in OLD
        src = matrix(k) / (k + ".npz")
        video = raw(k)
    with np.load(src, allow_pickle=False) as f:
        inputs = {
            key: f[key]
            for key in f.files
            if key not in ("target", "g", "negativeStop", "stable")
        }
    results = batch(inputs, video)
    rows = read(src.with_suffix(".json"))
    if k in OLD:
        prior = read(HISTORY / "lecturas" / (k + ".json"))
        assert len(prior) == len(rows)
    else:
        meta = {r["key"]: r for r in read(CACHE / k / "banco/estres/reto.json")}
    seen = []
    for j, r in enumerate(rows):
        i = r.pop("index")
        if i is not None:
            seen.append(i)
        result = (
            results[i]
            if i is not None
            else {"244": None, "286": None, "292": None, "via": "sin registro"}
        )
        assert bool(r["244"]) == bool(result["244"])
        if r["244"]:
            assert abs(r["244"]["t90"] - result["244"]["t90"]) < 1.0e-5
        if k in OLD:
            previous = prior[j]
            assert all(r[f] == previous[f] for f in ("key", "T", "seed"))
            for f in ("244", "286"):
                assert bool(previous[f]) == bool(result[f]), (k, r["key"], f)
                if previous[f]:
                    assert abs(previous[f]["t90"] - result[f]["t90"]) < 0.001
        else:
            m = meta[r["key"]]
            assert m["T"] == r["T"] and m["seed"] == r["seed"]
            r.update(
                glove=m["glove"],
                arm=m["arm90"],
                camera=m["camera81"],
                sha=m["sha"],
                ceiling=m["ceiling"],
            )
        r.update(result)
    assert sorted(seen) == list(range(len(results)))
    verify()
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(rows, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n"
    )
    tmp.replace(dest)
    return k, len(rows)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    DEST.mkdir(exist_ok=True)
    names = OLD if sys.argv[1] == "archivo" else sys.argv[1:]
    with ProcessPoolExecutor(min(len(names), 3)) as pool:
        for result in pool.map(run, names):
            print(*result, flush=True)
