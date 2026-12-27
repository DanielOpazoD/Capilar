"""Evaluación exploratoria posterior del veto. Jamás asignar al otro dedo un tiempo calculado."""

import json
import sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from rutas538 import HERE, WORK
from extraer536 import one, root
from sensor534 import read
from identidad538 import identity
from metricas538 import counts
from optica538 import WINDOWS


def screen(r):
    b = root(r["seed"])
    meta = json.loads((b / f"meta/{r['seed']}.json").read_text())
    h = round(30 * next(p["start"] for p in meta if p["key"] == r["key"]))
    _, f, t = read(b / "clips" / (r["key"] + ".mp4"), h - round(30 * r["pre"]), h + 30)
    return identity(f, t, r)


def batch(s):
    one(s)
    with np.load(WORK / f"features/{s}.npz") as f:
        x = f["x"]
        m = json.loads(str(f["meta"]))
    return x, m, [screen(r) for r in m]


def assemble():
    with ProcessPoolExecutor(8) as pool:
        parts = list(pool.map(batch, range(31086001, 31086041)))
    x = np.concatenate([v[0] for v in parts])
    m = sum([v[1] for v in parts], [])
    e = sum([v[2] for v in parts], [])
    np.savez_compressed(
        HERE / "Vecinos538.npz", x=x, meta=json.dumps(m), identity=json.dumps(e)
    )


def audit(tag):
    from diagnostico538 import pack
    from decision538 import decide
    from lector538 import limits

    with np.load(HERE / (tag + "538.npz")) as f:
        x = f["x"]
        m = json.loads(str(f["meta"]))
        e = json.loads(str(f["identity"])) if "identity" in f else None
    z = pack(x, m)
    out = {}
    checked = {}
    for k, mat in zip(WINDOWS, z):
        before = [decide(row, limits())["538"] for row in mat]
        after = before.copy()
        for i, v in enumerate(before):
            if v is None:
                continue
            if i not in checked:
                checked[i] = e[i] if e else screen(m[i])
            if checked[i]["veto"]:
                after[i] = None
        out[str(k)] = {"original": counts(m, k, before), "veto": counts(m, k, after)}
    return dict(results=out, checks=checked)


if __name__ == "__main__":
    if "--pack" in sys.argv:
        assemble()
    tag = "Replica" if "--replica" in sys.argv else "Vecinos"
    result = audit(tag)
    (HERE / f"Veto{tag}538.json").write_text(json.dumps(result, indent=2) + "\n")
    print([v for v in result["checks"].items() if v[1]["veto"]])
