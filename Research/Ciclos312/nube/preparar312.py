"""Generar vistas de entrenamiento cambiando únicamente la referencia previa."""

import hashlib
import json
from pathlib import Path

import numpy as np
from atlas181 import detail
from datos186 import transform
from reticula264 import raw

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[2] / "build"
PREV = BUILD / "ciclos306/nube/banco306.npz"
BASE = "cd1d97176374619d743ac9f16a0ab634644f8357e31eb3857c6fedab4394ca37"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project(x):
    return np.concatenate(
        [transform(detail(x[i : i + 48])) for i in range(0, len(x), 48)]
    )


def exchange(x, y, src):
    """Intercambio en ambos sentidos entre pares con la misma luz y el mismo desenlace."""
    ids = y[y[:, 44] >= 0, 44:52].astype(int)
    assert len(np.unique(ids)) == ids.size
    assert (y[ids[:, ::2], 0] == 1).all() and (y[ids[:, 1::2], 0] == 0).all()
    v = ids.ravel()
    w = ids[:, [4, 5, 6, 7, 0, 1, 2, 3]].ravel()
    assert np.array_equal(y[v, :2], y[w, :2])
    assert np.array_equal(y[v, 5:44], y[w, 5:44])
    z = src[v]
    np.testing.assert_allclose(project(z), x[v], atol=1e-6)
    z[:, 0] = src[w, 0]
    alt = x.copy()
    alt[v] = project(z)
    return np.concatenate([x, alt], axis=-1), len(v)


def make():
    old = json.loads((HERE.parents[1] / "Ciclos306/nube/matrices.json").read_text())
    assert digest(PREV) == old["input"] == BASE
    report = {
        "previous": BASE,
        "source": digest(Path(__file__)),
        "cohorts": old["cohorts"],
        "labels": old["labels"],
        "hashes": {},
        "shapes": {},
    }
    out = {}
    with np.load(PREV, allow_pickle=False) as f:
        for group, name in [("entrena", "train"), ("verifica", "validation")]:
            x = f[group + "_x"]
            y = f[group + "_label"]
            z, n = exchange(x, y, raw(name))
            report["labels"][group]["exchanged"] = n
            out[group + "_x"] = z
            out[group + "_label"] = y
    for k, v in out.items():
        assert np.isfinite(v).all() and v.dtype == np.float32
        report["hashes"][k] = hashlib.sha256(v.tobytes()).hexdigest()
        report["shapes"][k] = v.shape
    dst = BUILD / "ciclos312/nube/banco312.npz"
    with dst.open("xb") as f:
        np.savez_compressed(f, **out)
    report["input"] = digest(dst)
    (HERE / "matrices.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["labels"], report["input"])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    make()
