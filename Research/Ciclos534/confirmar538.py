"""Replicación posterior con nuevos sujetos. Comparar la unión con ambas rutas solas."""

import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from rutas538 import WORK, HERE
from metricas538 import counts
from decision538 import decide
from lector538 import limits
from diagnostico538 import pack
from optica538 import WINDOWS
from sellar538 import verify

SEEDS = [*range(31084001, 31084033), *range(31085001, 31085033)]


def one(s):
    from anterior536 import extract
    from extraer536 import one as process

    process(s)
    return extract(s)


def assemble():
    with ProcessPoolExecutor(8) as pool:
        parts = list(pool.map(one, SEEDS))
    from politica532 import run
    from sellar532 import verify as previous

    previous()
    y = np.concatenate([p[0] for p in parts])
    info = sum([p[1] for p in parts], [])
    prior = run(y, info)
    xs = []
    m = []
    for s in SEEDS:
        with np.load(WORK / f"features/{s}.npz") as f:
            xs.append(f["x"])
            m.extend(json.loads(str(f["meta"])))
    assert [r["key"] for r in m] == [r["key"] for r in info]
    np.savez_compressed(
        HERE / "Replica538.npz",
        x=np.concatenate(xs),
        meta=json.dumps(m),
        old=json.dumps([r["primary"] for r in prior], default=float),
    )


def main():
    verify()
    with np.load(HERE / "Replica538.npz") as f:
        x = f["x"]
        meta = json.loads(str(f["meta"]))
        old = json.loads(str(f["old"]))
    assert len(meta) == 576 and sorted(set(r["seed"] for r in meta)) == SEEDS
    scores = pack(x, meta)
    report = {}
    for k, mat in zip(WINDOWS, scores):
        answers = [decide(v, limits()) for v in mat]
        values = {name: [v[name] for v in answers] for name in ["538", "sensible"]}
        if k == "corto":
            values["532"] = old
            values["union"] = [
                p if p is not None else q for p, q in zip(old, values["sensible"])
            ]
        report[str(k)] = {name: counts(meta, k, arr) for name, arr in values.items()}
    (HERE / "Confirmacion538.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["corto"])


if __name__ == "__main__":
    import sys

    if "--pack" in sys.argv:
        assemble()
    main()
