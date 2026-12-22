"""Corregir el error residual y estimar su tamaño en toda la distribución de tiempos."""

from bosque231 import export, apply
from rutas246 import T, ROOT, DEV
import numpy as np


def design(d, f):
    c = d["color"]
    a = d["aux"]
    y = c[:, :, 1]
    # El tiempo de referencia, las claves y el brazo del simulador no entran en el diseño.
    norm = y / y[:, :2].mean(1, keepdims=True).clip(4)
    times = 0.5 + 0.25 * np.arange(38)
    raw = d["x"]
    local = []
    for off in [-1, -0.5, 0, 0.5, 1]:
        w = (1 - abs(times - (f["t"] + off)[:, None].clip(0.5, 9.75)) / 0.25).clip(0, 1)
        local.append(np.einsum("ij,ijk->ik", w, c))
    measures = np.column_stack(
        [
            f["t"],
            f["clock"],
            f["x"][:, :110],
            d["u"],
            d["q238"],
            d["s"],
            d["z"],
            f["optical"],
            f["rg"],
            norm[:, 2::2].clip(-1, 1.5),
            *local,
            a[:, -4:].mean(1),
            np.ptp(raw[:, :, 0:5], 1),
        ]
    )
    assert np.isfinite(measures).all()
    return measures.astype("f")


def fit(x, f, t, mask):
    from sklearn.ensemble import ExtraTreesRegressor

    use = mask & np.isfinite(t)
    err = t[use] - f["t"][use]
    y = np.column_stack(
        [
            err.clip(-0.85, 0.85),
            abs(err) < 0.5,
            abs(err) < 1,
            abs(err).clip(0, 1),
            np.sign(err) * (abs(err) >= 0.35),
            abs(err) < 0.25,
        ]
    )
    w = np.where(f["admitted"][use], 1.15, np.where(f["prior"][use] > 1, 1, 0.55))
    tree = ExtraTreesRegressor(
        n_estimators=148,
        n_jobs=3,
        random_state=250,
        max_depth=11,
        min_samples_leaf=6,
        max_features=0.26,
    )
    tree.fit(x[use], y, sample_weight=w)
    model = export(tree)
    np.testing.assert_allclose(apply(x[:64], model), tree.predict(x[:64]), atol=2e-7)
    return model


def train(d, f, t, g, pilot):
    x = design(d, f)
    cv = np.zeros((len(x), 6))
    for k in DEV:
        keep = g != k
        cv[~keep] = apply(x[~keep], fit(x, f, t, keep))
    if not pilot:
        np.savez_compressed(
            ROOT / "Bosque250.npz", **fit(x, f, t, np.ones(len(x), bool))
        )
    return cv
