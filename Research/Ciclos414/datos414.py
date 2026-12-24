"""Datos de velocidad y forma. Los índices de emparejamiento nunca entran a la red."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Y = HERE.parents[1] / "build/ciclos414"
W = Y.parent / "ciclos408"
V = Y.parent / "ciclos402"


def attach(x, y, tr):
    from datos408 import merge

    assert y.shape[1] == 43
    xt, yt = merge(x, np.delete(y, 41, axis=1), tr)
    assert np.array_equal(y[:, :41], yt[: len(y), :41])
    yt[: len(y)] = y
    u = tr["trios"].ravel()
    ids = np.r_[u, np.setdiff1d(np.arange(len(tr["T"])), u)]
    rev = np.argsort(ids) + len(y)
    pairs = tr["formas"]
    assert pairs.ndim == 2 and pairs.shape[1] == 2 and len(pairs) > 0
    assert len(np.unique(pairs)) == pairs.size and np.all(tr["T"][pairs] > 0)
    for k in ("T", "seed", "crf", "motion", "light"):
        assert np.array_equal(tr[k][pairs[:, 0]], tr[k][pairs[:, 1]])
    assert (tr["double"][pairs] == [False, True]).all()
    dest = rev[pairs]
    mate = np.full(len(yt), -1, dtype="f")
    mate[dest[:, 0]] = dest[:, 1]
    mate[dest[:, 1]] = dest[:, 0]
    result = np.insert(yt, 41, mate, axis=1)
    assert np.array_equal(result[dest[:, 0], 0], result[dest[:, 1], 0])
    assert np.all(result[dest, 2] == [0, 1])
    return xt, result


def export():
    old = W / "nube/banco408.npz"
    prior = json.loads((HERE.parent / "Ciclos408/nube/matrices.json").read_text())
    assert sha256(old.read_bytes()).hexdigest() == prior["input"]
    tr = dict(np.load(Y / "trios/trios415.npz", allow_pickle=False))
    assert set(tr["seed"]) == set(range(30903001, 30903025))
    data = dict(np.load(old, allow_pickle=False))
    data["entrena_x"], data["entrena_label"] = attach(
        data["entrena_x"], data["entrena_label"], tr
    )
    data["verifica_label"] = np.insert(data["verifica_label"], 41, -1, axis=1)
    assert all(
        v.dtype == np.dtype("float32") and np.isfinite(v).all() for v in data.values()
    )
    p = Y / "nube/banco414.npz"
    np.savez_compressed(p, **data)
    d = {
        "input": sha256(p.read_bytes()).hexdigest(),
        "historical": prior["input"],
        "source": sha256(Path(__file__).read_bytes()).hexdigest(),
        "modules": {"../Ciclos408/datos408.py": prior["source"]},
        "hashes": {k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
        "additional": len(tr["X"]),
        "trios": len(tr["trios"]),
        "forms": len(tr["formas"]),
        "n": len(data["entrena_x"]),
        "v": len(data["verifica_x"]),
    }
    (HERE / "nube/matrices.json").write_text(json.dumps(d, indent=2) + "\n")
    print(d["n"], d["v"], d["trios"], d["forms"], d["input"])


if __name__ == "__main__":
    export()
