"""El sensor no recibe la identidad de mano, el códec ni el tiempo de referencia."""

import json
from hashlib import sha256
import numpy as np
from banco532 import b
from rutas532 import HERE, WORK
from tejido529 import TIMES


def read_groups(*groups):
    rows = []
    matrix = []
    for g in groups:
        for seed in b.GROUPS[g]:
            with np.load(WORK / f"features/{seed}.npz") as z:
                rows += json.loads(str(z["meta"]))
                matrix.append(z["x"])
    return np.concatenate(matrix), rows


def prepare():
    data = {}
    seeds = {}
    for k, groups in [
        ("entrena", ["ajusteA", "ajusteB"]),
        ("verifica", ["validacion"]),
    ]:
        x, meta = read_groups(*groups)
        y = []
        seeds[k] = [s for g in groups for s in b.GROUPS[g]]
        for s in seeds[k]:
            for r in json.loads((b.ROOT / f"meta/{s}.json").read_text()):
                m = meta[len(y)]
                assert m["key"] == r["key"]
                curve = np.asarray(r["recovery"] or [0.0] * 301)
                t = r["T"]
                y.append(
                    [
                        float(r["case"] != "nula"),
                        float(t is not None and t <= m["available"]),
                        t or 0,
                        *np.interp(
                            TIMES + m["onset"] - m["pre"],
                            np.arange(len(curve)) / 30,
                            curve,
                        ),
                    ]
                )
        data[k + "_x"] = x
        data[k + "_label"] = np.array(y, "f")
    assert not set(seeds["entrena"]) & set(seeds["verifica"])
    path = WORK / "nube/banco531.npz"
    np.savez_compressed(path, **data)
    card = dict(
        input=sha256(path.read_bytes()).hexdigest(),
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
        seeds=seeds,
        n=len(data["entrena_x"]),
        v=len(data["verifica_x"]),
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")


if __name__ == "__main__":
    prepare()
