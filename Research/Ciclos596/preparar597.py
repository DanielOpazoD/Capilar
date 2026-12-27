"""Paquete de entrenamiento para Cloud Run sin registros personales ni bancos de examen."""

import json
from hashlib import sha256

import numpy as np

from banco596 import BLOCKS, HERE, WORK


def quantize(x):
    # Diferencias reversibles después de redondear. Máximo error de entrada de 0,00025.
    xi = np.rint(x * 2000).astype("<i2")
    return np.diff(xi, axis=1, prepend=np.zeros_like(xi[:, :1]))


def weights():
    root = HERE.parent / "Ciclos590/nube/pesos"
    v = []
    for i in range(8, 12):
        file = root / f"color{i}.npz"
        assert (
            sha256(file.read_bytes()).hexdigest()
            == json.loads(file.with_suffix(".json").read_text())["sha256"]
        )
        with np.load(file, allow_pickle=False) as f:
            v.append(np.concatenate([f[k].ravel() for k in sorted(f.files)]))
    return np.stack(v)


def build():
    data = {"initial": weights()}
    for name in ("entrena", "verifica"):
        with np.load(WORK / f"{name}.npz") as f:
            x = f["x"]
            y = f["prior"]
        teacher = np.load(WORK / f"{name}_588b.npy")
        assert (
            len(x) == BLOCKS[name][1] * 8
            and y.shape == (len(x), 103)
            and teacher.shape == (len(x), 106)
        )
        data[name + "_x"] = quantize(x)
        data[name + "_label"] = np.c_[y, teacher].astype("f")
        assert np.isfinite(data[name + "_label"]).all()
        print(name, len(x), teacher[:, 102].reshape(-1, 8).sum(0), flush=True)
    dest = WORK / "nube/banco597.npz"
    np.savez_compressed(dest, **data)
    card = {
        "input": sha256(dest.read_bytes()).hexdigest(),
        "hashes": {k: sha256(a.tobytes()).hexdigest() for k, a in data.items()},
        "initial": data["initial"].shape,
        "seeds": BLOCKS,
        "profesor": "588B",
        "origen": "594, geometría, redes 8-11",
    }
    (HERE / "nube/matrices.json").write_text(
        json.dumps(card, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    build()
