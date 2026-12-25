"""Reloj óptico y diagnóstico de cambios de dirección en el espacio RGB del pulpejo."""

import sys

import numpy as np
from ajuste586 import _profile
from arbol579 import matrix, score

from banco590 import HERE, WORK

PATH = HERE / "bosque592.npz"


def characterize(x):
    # Ignorar los cuatro canales de referencia incluso en el laboratorio.
    x = x[:, :, :20].astype(float)
    r = x[:, :, 12]
    rgb = np.stack([r, x[:, :, 7] - x[:, :, 8], x[:, :, 10] - x[:, :, 9] / 3], 2)
    initial = rgb[:, :3].mean(1)
    axis = initial / np.maximum(0.1, np.linalg.norm(initial, axis=1))[:, None]
    main = np.einsum("ntc,nc->nt", rgb, axis)
    transverse = rgb - main[:, :, None] * axis[:, None, :]
    noise = np.maximum(x[:, 0, 18], 0.001)

    def clock(y):
        d, p, a, e, s, m, l = _profile(y / 22, noise / 66)
        return {"d": d, "p": p, "a": 22 * a, "e": e, "s": s, "m": m, "l": l}

    info = clock(-r)
    multi = clock(main)
    green = clock(rgb[:, :, 2])
    info.update(
        **{"rgb_" + k: v for k, v in multi.items()},
        **{"g_" + k: v for k, v in green.items()},
    )
    info["dist"] = abs(info["d"] - multi["d"])
    info["angle"] = axis[:, 2]
    info["axisR"] = axis[:, 0]
    info["G"] = initial[:, 2]
    info["noise"] = noise
    info["snr"] = info["a"] / noise
    info["ring"] = np.max(np.abs(x[:, :, 4]), 1)
    info["trust"] = x[:, 0, 19]
    # Desacoplar la trayectoria óptica del movimiento en dirección perpendicular.
    # Ventanas contiguas de 0,5 s. El máximo de segunda diferencia examina
    # cambios locales de pendiente que el tiempo promedio oculta.
    arrays = {
        "u": transverse[:, :, 0],
        "v": transverse[:, :, 1],
        "y": main,
        "s": x[:, :, 11],
        "shine": x[:, :, 13],
        "tx": x[:, :, 16],
        "green": rgb[:, :, 2],
    }
    for key, a in arrays.items():
        y = a[:, 1:].reshape(len(x), 20, 5)
        mean = y.mean(2)
        floor = np.maximum(0.001, y.std(2).mean(1))
        diff = np.diff(mean, 2, axis=1)
        info[key + "_sigma"] = floor
        info[key + "_end"] = mean[:, -3:].mean(1)
        info[key + "_high"] = abs(mean[:, 3:]).max(1)
        info[key + "_kink"] = abs(diff[:, 3:]).max(1) / floor
        info[key + "_drift"] = np.ptp(mean[:, 9:], axis=1) / floor
    return info


def batch(x):
    parts = [characterize(x[j : j + 384]) for j in range(0, len(x), 384)]
    return {k: np.concatenate([v[k] for v in parts]) for k in parts[0]}


def learn():
    from sklearn.ensemble import ExtraTreesClassifier

    with np.load(WORK / "nube/banco591.npz", allow_pickle=False) as data:
        q = batch(data["entrena_x"])
        y = data["entrena_label"]
    a = matrix(q)
    t = (y[:, 0] > 0) & (abs(0.5 * (q["d"] + q["rgb_d"]) - y[:, 1]) < 0.5)
    model = ExtraTreesClassifier(
        n_estimators=112,
        min_samples_leaf=4,
        max_features=0.44,
        max_depth=18,
        n_jobs=3,
        random_state=592,
    ).fit(a, t)
    # Serialización sin pickle, con los índices absolutos del lector 579.
    parts = []
    offset = 0
    for estimator in model.estimators_:
        tree = estimator.tree_
        vals = tree.value[:, 0]
        prob = vals[:, 1] / vals.sum(1)
        parts.append(
            np.c_[
                tree.feature,
                tree.threshold,
                tree.children_left + offset,
                tree.children_right + offset,
                prob,
            ]
        )
        offset += len(prob)
    starts = np.cumsum([0] + [len(p) for p in parts[:-1]])
    np.savez_compressed(
        PATH, tree=np.vstack(parts), starts=starts, keys=np.array(sorted(q))
    )
    np.testing.assert_allclose(score(q, PATH), model.predict_proba(a)[:, 1], atol=1e-7)


def physical(x):
    q = batch(x)
    q["support"] = score(q, PATH)
    return q


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name == "train":
            learn()
        else:
            with np.load(WORK / f"{name}_x.npz") as f:
                q = physical(f["optica"])
            np.savez(WORK / f"{name}_fisica.npz", **q)
        print(name, flush=True)
