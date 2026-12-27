"""Estados del mismo tejido en una secuencia de 19 observaciones."""

import json
from hashlib import sha256
import numpy as np
from rutas508 import HERE, WORK


def feature(x):
    if x.ndim != 3 or x.shape[1:] != (19, 372) or not np.isfinite(x).all():
        raise ValueError("Señales incompatibles")
    # 25 celdas del centro de la huella y cuatro referencias laterales.
    a = x[:, :, 248:364].reshape(len(x), 19, 29, 4)
    center = a[:, :, :25]
    outside = a[:, :, 25:]

    def channel(g):
        # Definición en los canales ópticos del pulpejo del simulador.
        r, v, b, _ = np.moveaxis(g, -1, 0)
        return np.stack((v - r, v - b, v, (v + r + b) / 3), -1)

    def stat(g):
        u = channel(g)
        return np.where(g[..., 3:] > 0.5, u, 0)

    c = stat(center)
    ref = stat(outside)
    norm = np.maximum((outside[:, :, :, 3:] > 0.5).sum(2), 1)
    base = ref.sum(2) / norm
    # Cinco regiones con soporte parcialmente solapado.
    ix = np.arange(25).reshape(5, 5)
    regions = [ix[1:4, 1:4], ix[:2], ix[3:], ix[:, :2], ix[:, 3:]]
    means = []
    for grid in regions:
        z = grid.ravel()
        ok = center[:, :, z, 3:] > 0.5
        diff = (c[:, :, z] - base[:, :, None]) * ok
        means.append(diff.sum(2) / np.maximum(ok.sum(2), 1))
    zones = np.concatenate(means, -1)
    delta = np.diff(zones, axis=1, prepend=zones[:, :1])
    aux = np.concatenate([zones, delta, base, np.std(c, axis=2)], axis=2)
    y = np.concatenate([x, aux], -1).astype("f")
    if not np.isfinite(y).all() or y.shape[2] != 420:
        raise ValueError("Señal inválida")
    return y


def export():
    src = WORK.parent / "ciclos486/nube/banco489.npz"
    card = json.loads((HERE.parent / "Ciclos486/nube/matrices.json").read_text())
    assert sha256(src.read_bytes()).hexdigest() == card["input"]
    assert (
        len(set(sum(card["seeds"].values(), []))) == 472
        and max(sum(card["seeds"].values(), [])) < 31041000
    )
    with np.load(src, allow_pickle=False) as z:
        arrays = {k: feature(z[k]) if k.endswith("_x") else z[k] for k in z.files}
    for group in ["entrena", "verifica"]:
        y = arrays[group + "_label"].reshape(-1, 9, 42)
        assert np.all(y[:, :, 3] == y[:, :1, 3])
        assert (
            (y[:, :3, 0] > 0).all()
            and (y[:, 3:6, 1] == 1).all()
            and (y[:, 3:, 0] == 0).all()
        )
        assert len(y) == len(card["seeds"][group])
    dest = WORK / "nube/banco505.npz"
    np.savez_compressed(dest, **arrays)
    info = dict(
        n=card["n"],
        v=card["v"],
        seeds=card["seeds"],
        previous=card["input"],
        input=sha256(dest.read_bytes()).hexdigest(),
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in arrays.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(info, indent=2) + "\n")
    print(info["n"], info["v"], info["input"])


if __name__ == "__main__":
    export()
