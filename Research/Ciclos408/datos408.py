"""Combinar perfiles históricos con tríos sin exponer las etiquetas al predictor."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
W = HERE.parents[1] / "build/ciclos408"
V = W.parent / "ciclos402"


def merge(x, y, tr):
    # Identificar los tríos por posición en el lote, sin introducir metadatos en X.
    idx = tr["trios"]
    u = idx.ravel()
    assert len(np.unique(u)) == len(u) and idx.shape[1] == 3 and len(idx) > 0
    assert (np.diff(tr["T"][idx], axis=1) > 0).all()
    for k in ("seed", "motion", "crf", "double"):
        assert (np.diff(tr[k][idx].astype(int), axis=1) == 0).all()
    ids = np.r_[u, np.setdiff1d(np.arange(len(tr["T"])), u)]
    rev = np.argsort(ids)
    a = tr["labels"][ids].copy()
    assert np.allclose(a[:, 0], tr["T"][ids]) and len(ids) == len(a)
    mates = a[:, -1].astype(int)
    linked = mates >= 0
    a[linked, -1] = len(y) + rev[mates[linked]]
    yy = np.vstack([y, a])
    pos = np.full(len(yy), -1, dtype="f")
    pos[len(y) : len(y) + len(u)] = np.tile(np.arange(3), len(idx))
    yy = np.insert(yy, -1, pos, axis=1)
    rows = np.flatnonzero(yy[:, -1] >= 0)
    partners = yy[rows, -1].astype(int)
    assert (yy[partners, -1] == rows).all()
    return np.concatenate((x, tr["X"][ids])), yy


def export():
    old = V / "nube/banco402.npz"
    prior = json.loads((HERE.parent / "Ciclos402/nube/matrices.json").read_text())
    assert sha256(old.read_bytes()).hexdigest() == prior["input"]
    tr = dict(np.load(W / "trios/trios408.npz", allow_pickle=False))
    assert set(tr["seed"]) == set(range(30803001, 30803025))
    data = dict(np.load(old, allow_pickle=False))
    data["entrena_x"], data["entrena_label"] = merge(
        data["entrena_x"], data["entrena_label"], tr
    )
    data["verifica_label"] = np.insert(data["verifica_label"], -1, -1, axis=1)
    assert all(
        v.dtype == np.dtype("float32") and np.isfinite(v).all() for v in data.values()
    )
    p = W / "nube/banco408.npz"
    np.savez_compressed(p, **data)
    card = {
        "input": sha256(p.read_bytes()).hexdigest(),
        "historical": prior["input"],
        "source": sha256(Path(__file__).read_bytes()).hexdigest(),
        "modules": {},
        "hashes": {k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
        "additional": len(tr["X"]),
        "trios": len(tr["trios"]),
        "n": len(data["entrena_x"]),
        "v": len(data["verifica_x"]),
    }
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["n"], card["v"], card["trios"], card["input"])


if __name__ == "__main__":
    export()
