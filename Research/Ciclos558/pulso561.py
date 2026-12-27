"""Comprobación local de avance residual con tiempos, órganos y códecs emparejados."""

import numpy as np
from decision556 import export, route

from camara558 import T
from densidad561 import ALL, read
from paneles558 import HERE
from referencia559 import hue
from secuencia560 import clip, limits, setdata


def recent(a):
    h = (a[:, :, 59] > 0.5).sum(1) - 1
    assert (h >= 20).all()
    # Tiempo invertido respecto del último cuadro visible de cada archivo.
    x = a[np.arange(len(a))[:, None], h[:, None] - np.arange(15)]
    inc = x[:, :, 63:].reshape(len(x), 15, 3, 19)
    w = x[:, :, 45]
    tissue = x[:, :, 36:39]
    fal = x[:, :, 39:42]
    scene = x[:, :, 42:45]
    ext = x[:, :, 60:63]
    colors = np.stack(
        [
            hue(tissue),
            hue(tissue - fal),
            hue(tissue - ext),
            hue(tissue - scene),
            hue(fal),
            hue(scene),
            tissue[:, :, 0] - tissue[:, :, 1],
            tissue[:, :, 2] - tissue[:, :, 0],
            w,
        ],
        2,
    )
    features = []
    # Los métodos coinciden en el instante final y el conjunto de puntos válidos.
    for length in (3, 6, 11):
        h0 = inc[:, :length]
        brightness = colors[:, :length]
        duration = np.linspace(1, -1, length)
        trend = np.einsum("k,nkj->nj", duration, brightness) / (duration @ duration)
        residual = (
            brightness
            - brightness.mean(1, keepdims=True)
            - duration[:, None] * trend[:, None, :]
        )
        error = residual.std(1)
        features.extend(
            [
                trend,
                error,
                trend / (0.025 + error),
                h0.mean(1).reshape(len(x), -1),
                h0.std(1).reshape(len(x), -1),
            ]
        )
    features.extend([inc[:, 0].reshape(len(x), -1), x[:, :7, 45:48].mean(1)])
    return np.column_stack(features).astype("f")


def fit():
    from sklearn.ensemble import ExtraTreesClassifier

    from optica559 import labels

    d = setdata("forma")
    z = np.concatenate([read(s) for s in ALL["forma"]])
    y = np.concatenate(
        [
            labels(s, u, m)
            for s, u, m in zip(
                ALL["forma"],
                np.split(d["z"], len(ALL["forma"])),
                [d["m"][i : i + 9] for i in range(0, len(z), 9)],
                strict=True,
            )
        ]
    )
    # Contrastar recuperaciones que se mantienen activas con sus detenciones de igual duración.
    # El estado ya visible se requiere para no etiquetar por anticipado una pareja idéntica.
    xs = []
    ys = []
    for cut in [5, 6, 7, 8]:
        v = clip(z, limits(d, cut))
        h = (v[:, :, 59] > 0.5).sum(1) - 1
        a = recent(v)
        f = y[np.arange(len(y)), 2 + h]
        rate = y[np.arange(len(y)), 2 + 4 * len(T) + h]
        i = np.arange(len(y))[np.arange(len(y)) % 9 < 3]
        use = i[(f[i] >= 0.9) & (f[i] - f[i + 3] > 0.009) & (rate[i] > 0.008)]
        assert np.all(y[use, 1] > 0) and not y[use + 3, 1].any()
        xs.extend([a[use], a[use + 3]])
        ys.extend([np.ones(len(use)), np.zeros(len(use))])
    x = np.vstack(xs)
    y = np.concatenate(ys)
    forest = ExtraTreesClassifier(
        n_estimators=224,
        max_depth=9,
        min_samples_leaf=5,
        max_features=0.22,
        random_state=56199,
        n_jobs=3,
    )
    forest.fit(x, y)
    p = export(forest)
    np.testing.assert_allclose(route(x, p), forest.predict_proba(x)[:, 1], atol=1e-10)
    np.savez_compressed(HERE / "Avance561.npz", **p)
    print("Pares de observaciones en desarrollo", len(y) // 2, flush=True)


def scores(a):
    with np.load(HERE / "Avance561.npz", allow_pickle=False) as f:
        return route(recent(a), dict(f))


if __name__ == "__main__":
    fit()
