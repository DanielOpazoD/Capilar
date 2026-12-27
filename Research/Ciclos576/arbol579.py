"""Aprender fiabilidad de la reconstrucción física sin consumir las predicciones neuronales."""

from functools import lru_cache

import numpy as np

from firma579 import geometry
from observacion576 import HERE, WORK
from perfil578 import profile


def variables(x):
    q = profile(x)
    a = np.nan_to_num(x.astype(float), posinf=0, neginf=0)
    q.update(geometry(a, q["d"], q["shape"]))
    u = a[:, :, 40]
    scale = np.maximum(0.02, a[:, :, 41].mean(1))
    blocks = u[:, 1:].reshape(len(x), -1, 5).mean(2)
    q.update(
        ratio=a[:, 0, 51] / np.maximum(0.003, a[:, 0, 50]),
        ampG=a[:, 0, 57] / q["amp"],
        theta=a[:, 0, 49],
        luz=np.max(abs(a[:, :, 52]), 1) / q["amp"],
        textura=scale,
        oscilacion=np.ptp(blocks, 1) / scale,
        deriva=(blocks[:, -2:].mean(1) - blocks[:, :2].mean(1)) / scale,
        maxima=np.max(abs(blocks), 1) / scale,
        finTextura=blocks[:, -3:].mean(1) / scale,
        textureRatio=np.mean(np.abs(u), 1) / q["amp"],
    )
    planar = np.where(q["static"][:, None], a[:, :, 26], a[:, :, 55])
    intensity = np.where(q["static"][:, None], a[:, :, 34], a[:, :, 57])
    dot = planar / np.maximum(0.12, -planar[:, 0:1]) + intensity / np.maximum(
        0.12, intensity[:, 0:1]
    )
    q.update(chrom=np.sqrt((dot**2).mean(1)), lastChrom=abs(dot[:, -5:].mean(1)))
    return q


def matrix(v):
    return np.column_stack([v[k] for k in sorted(v)]).astype("f")


def train(x, y, destination):
    from sklearn.ensemble import ExtraTreesClassifier

    samples = []
    for i in range(0, len(x), 512):
        samples.append(variables(x[i : i + 512]))
    q = {k: np.concatenate([v[k] for v in samples]) for k in samples[0]}
    m = matrix(q)
    target = (y[:, 0] > 0) & (abs(q["d"] - y[:, 1]) < 0.50)
    model = ExtraTreesClassifier(
        n_estimators=96,
        min_samples_leaf=3,
        max_features=0.40,
        max_depth=19,
        random_state=579,
        n_jobs=4,
    )
    model.fit(m, target)
    # Exportación numérica. La aplicación de las reglas no requiere pickle ni sklearn.
    parts = []
    offset = 0
    for tree in model.estimators_:
        t = tree.tree_
        v = t.value[:, 0]
        prob = v[:, 1] / v.sum(1)
        parts.append(
            np.column_stack(
                [
                    t.feature,
                    t.threshold,
                    t.children_left + offset,
                    t.children_right + offset,
                    prob,
                ]
            )
        )
        offset += len(prob)
    starts = np.cumsum([0] + [len(p) for p in parts[:-1]])
    np.savez_compressed(
        destination, tree=np.vstack(parts), starts=starts, keys=np.array(sorted(q))
    )
    np.testing.assert_allclose(
        model.predict_proba(m)[:, 1], score(q, destination), atol=1e-7
    )


@lru_cache(None)
def load(path):
    with np.load(path, allow_pickle=False) as z:
        tree = z["tree"]
        return (
            tree[:, 0].astype(int),
            tree[:, 1],
            tree[:, 2].astype(int),
            tree[:, 3].astype(int),
            tree[:, 4],
            z["starts"],
            z["keys"].tolist(),
        )


def score(q, path):
    index, threshold, left, right, value, start, names = load(path)
    if names != sorted(q):
        raise ValueError("Variables incompatibles")
    m = matrix(q)
    ans = np.zeros(len(m))
    rows = np.arange(len(m))
    for first in start:
        j = np.full(len(m), first)
        for _ in range(20):
            feat = index[j]
            choose = m[rows, feat] <= threshold[j]
            j = np.where(feat < 0, j, np.where(choose, left[j], right[j]))
        assert np.all(index[j] < 0)
        ans += value[j]
    return ans / len(start)


def assess(x):
    pieces = []
    for i in range(0, len(x), 512):
        pieces.append(variables(x[i : i + 512]))
    q = {k: np.concatenate([v[k] for v in pieces]) for k in pieces[0]}
    q["score"] = score(q, HERE / f"arbol{(x.shape[1] - 1) // 10}.npz")
    return q


if __name__ == "__main__":
    with np.load(WORK / "nube/banco577.npz") as train_data:
        x = train_data["entrena_x"]
        y = train_data["entrena_label"]
    for sec in [8, 10]:
        train(x[:, : sec * 10 + 1], y, HERE / f"arbol{sec}.npz")
        print("verificado", sec, flush=True)
