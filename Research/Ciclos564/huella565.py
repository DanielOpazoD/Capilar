"""Referencia de cada toma con contraste espacial y temporal. Trabaja sobre el vídeo ya seguido."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import numpy as np
from camara558 import GROUPS, J, T, store
from canales547 import quality
from densidad561 import increments
from nivel552 import IX
from optica559 import labels, load
from paneles558 import BLOCKS

from lotes564 import HERE, TEST, WORK

# El centro y doce regiones periféricas siguen el tejido de la malla 13 x 13.
C = (
    np.array(
        [(i, j) for i in range(-2, 3) for j in range(-2, 3) if abs(i) + abs(j) <= 2]
    )
    * 2.6
)
POINTS = np.indices((13, 13)).reshape(2, -1).T - 6
ZONE = np.argmin(((POINTS[:, None, :] - C) ** 2).sum(2), 1)
A = np.eye(13, dtype="f")[ZONE].T
A /= A.sum(1, keepdims=True)
D = 196


def basis(bgr):
    l = 22 * np.log(np.clip(bgr, 7, 250))
    b, g, r = l.transpose(3, 0, 1, 2)
    return np.stack((r - g, b - g, g), -1)


def project(x, raw, ab, z):
    # No se toma la mediana de todo el vídeo. Esta rama conoce el comienzo
    # de la retirada y el ancla temprana, y no dispone del reposo del teléfono.
    p = raw[:, IX[J]]
    q = ab[:, None, :, 2] * p[:, :, :, 3] * quality(p[:, :, :, :3]).min(-1)
    q = np.minimum(q, q[:, 1:2])
    log = basis(p[:, :, :, :3])
    ph = x[:, IX[J], 75:99].reshape(len(x), len(T), 8, 3)
    lp = basis(ph)
    shaft = np.median(lp - lp[:, 1:2], axis=2)
    v = log - log[:, 1:2] - shaft[:, :, None, :]
    w = A @ q[:, :, :, None]
    colors = (A @ (v * q[:, :, :, None])) / w.clip(0.04)
    # Congelar a los 2 s una dirección estimada de cambio inicial. Eliminar
    # la media espacial impide identificar luz uniforme como propagación local.
    hint = np.median(v[:, 6:9], axis=1, keepdims=True)
    mass = q.sum(2, keepdims=True).clip(0.05)

    def center(y):
        return y - (q[..., None] * y).sum(2, keepdims=True) / mass[..., None]

    templ = center(hint).clip(-3, 3)
    contrast = (q[..., None] * templ**2).sum(2) / mass

    def moments(a):
        u = center(a).clip(-4, 4)
        rms = np.sqrt((q[..., None] * u * u).sum(2) / mass)
        matched = (q[..., None] * templ * u).sum(2) / mass / np.sqrt(contrast + 0.02)
        return np.concatenate((matched, rms), 2)

    out = [
        moments(v),
        np.sqrt(contrast),
        np.median(abs(lp - lp[:, 1:2] - shaft[:, :, None]), axis=2),
    ]
    for length in [2, 5]:
        out.append(moments(v - v[:, np.maximum(0, np.arange(len(T)) - length)]))
    late = np.concatenate(out, 2)
    late[:, :8] = 0
    src = np.concatenate((z, colors.reshape(len(z), 39, 39), w[:, :, :, 0], late), 2)
    assert src.shape == (len(x), 39, D) and np.isfinite(src).all()
    return src.astype("f")


def build(seed):
    z, a, m = load(seed)
    with np.load(store(seed), allow_pickle=False) as f:
        x, raw = f["x"], f["raw"]
    r = increments(x, raw, a, z)
    return project(x, raw, a, r), z, m


def training(s):
    inp, z, m = build(s)
    y = labels(s, z, m)
    # La última columna supervisa duración hipotética. Nunca entra como característica.
    t = y[:3, 1]
    assert np.all(t > 0) and not y[3:, 1].any()
    return inp, np.column_stack([y, np.r_[t, t, np.zeros(3)]]).astype("f")


def main():
    batches = dict(
        entrena=GROUPS["entrena"] + BLOCKS["forma"], verifica=BLOCKS["epoca"]
    )
    allids = (
        sum(batches.values(), [])
        + GROUPS["ajuste"]
        + BLOCKS["margen"]
        + sum([list(range(i, i + n)) for i, n in TEST.values()], [])
    )
    assert len(allids) == len(set(allids))
    pack = {}
    with ProcessPoolExecutor(3) as pool:
        for key, series in batches.items():
            rows = []
            for j, row in enumerate(pool.map(training, series, chunksize=3)):
                if j % 40 == 0:
                    print(key, j, flush=True)
                rows.append(row)
            pack[key + "_x"] = np.concatenate([r[0] for r in rows])
            pack[key + "_label"] = np.concatenate([r[1] for r in rows])
    path = WORK / "nube/banco566.npz"
    assert not path.exists()
    np.savez_compressed(path, **pack)
    card = dict(
        seeds=batches,
        shapes={k: v.shape for k, v in pack.items()},
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in pack.items()},
        input=sha256(path.read_bytes()).hexdigest(),
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["shapes"], card["input"])


if __name__ == "__main__":
    main()
