"""600R comprueba si la estructura espacial conserva la dirección de color inicial."""

import sys

import numpy as np
from arbol579 import matrix, score

from banco596 import HERE, WORK
from decision598 import measure
from fisica598 import optics

TREE = HERE / "Contraste600.npz"


def descriptors(x, q):
    x = x.astype(float)
    out = {
        k: q[k]
        for k in (
            "d",
            "s",
            "m",
            "l",
            "a",
            "rgb_d",
            "rgb_s",
            "rgb_m",
            "rgb_l",
            "drift",
            "support",
            "g_s",
            "p",
            "rgb_p",
            "dist",
            "snr",
            "trust",
            "G",
            "angle",
            "axisR",
            "noise",
        )
    }
    # Frente al verde y al canal común se perfila una sola dirección difusa.
    rgb = np.stack(
        [x[:, :, 7], x[:, :, 7] - x[:, :, 8], x[:, :, 10] - x[:, :, 9] / 3], 2
    )
    axis = rgb[:, :5].mean(1)
    axis /= np.maximum(0.05, np.linalg.norm(axis, axis=1)[:, None])
    level = (rgb * axis[:, None]).sum(2)
    residual = rgb - level[:, :, None] * axis[:, None]
    # Explorar la curvatura en dirección transversal y longitudinal.
    # Separar cambios suaves de saltos que compensan una recuperación interrumpida.
    v = np.concatenate(
        [
            residual,
            level[:, :, None],
            x[:, :, [11, 12, 14, 15, 16, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29]],
        ],
        2,
    )
    blocks = v[:, 1:].reshape(len(v), 20, 5, -1)
    w = blocks.mean(2)
    scale = np.maximum(0.001, blocks.std(2).mean(1))
    slope = np.diff(w, axis=1)
    acc = np.diff(slope, axis=1)
    tail = w[:, -3:].mean(1)
    anchor = w[:, :2].mean(1)
    for k, z in (
        ("inicio", anchor),
        ("fin", tail),
        ("residuo", abs(tail) / scale),
        ("magnitud", np.ptp(w, 1) / scale),
        ("giro", np.max(abs(acc[:, 3:]), 1) / scale),
        ("temprana", np.max(abs(acc[:, :4]), 1) / scale),
        ("cambio", np.max(abs(slope[:, 7:]), 1) / scale),
        ("rugosidad", scale),
    ):
        for i, col in enumerate(z.T):
            out[f"{k}_{i}"] = col
    return out


def variables(x, q=None):
    if q is None:
        q = optics(x)
    parts = [
        descriptors(x[j : j + 384], {k: v[j : j + 384] for k, v in q.items()})
        for j in range(0, len(x), 384)
    ]
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def fit():
    from sklearn.ensemble import ExtraTreesClassifier

    with np.load(WORK / "entrena.npz") as f:
        x = f["x"]
        y = f["prior"][:, 0].astype(int)
    v = variables(x)
    m = matrix(v)
    model = ExtraTreesClassifier(
        n_estimators=144,
        max_depth=19,
        max_features=0.25,
        min_samples_leaf=4,
        random_state=600,
        n_jobs=4,
    ).fit(m, y)
    parts = []
    offset = 0
    for tree in model.estimators_:
        t = tree.tree_
        vals = t.value[:, 0]
        prob = vals[:, 1] / vals.sum(1)
        parts.append(
            np.c_[
                t.feature,
                t.threshold,
                t.children_left + offset,
                t.children_right + offset,
                prob,
            ]
        )
        offset += len(prob)
    starts = np.cumsum([0] + [len(p) for p in parts[:-1]])
    np.savez_compressed(
        TREE, tree=np.vstack(parts), starts=starts, keys=np.array(sorted(v))
    )
    np.testing.assert_allclose(score(v, TREE), model.predict_proba(m)[:, 1], atol=1e-7)
    print("Bosque", m.shape, offset, flush=True)


def extra(x, q):
    return score(variables(x, q), TREE)


def conservative(e, rule, check):
    t, s, a = measure(e, rule)
    # Exigir evidencia en ambos mecanismos. Solo se puede retirar una cifra.
    return np.where(
        a & (s > rule["corte"]) & (np.minimum(1, s) * check > rule["consenso"]),
        t,
        np.nan,
    )


if __name__ == "__main__":
    for k in sys.argv[1:]:
        if k == "entrenar":
            fit()
        else:
            with np.load(WORK / f"{k}.npz") as f, np.load(WORK / f"{k}_fis.npz") as q:
                np.save(WORK / f"{k}_contraste.npy", extra(f["x"], dict(q)))
            print(k, flush=True)
