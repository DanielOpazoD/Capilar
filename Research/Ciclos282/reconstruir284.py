"""Distribución retrospectiva de errores relativos al tiempo que propone el lector."""

import numpy as np
from bosque231 import apply, export
from reloj260 import paired_fit, transform

GRID = np.arange(-1, 1.001, 0.1)


def fit(a, d, pairs, train):
    from sklearn.ensemble import ExtraTreesRegressor

    x = d["x"]
    y = a["target"]
    t = a["t"]
    pos = np.isfinite(y)
    use = train & (t >= 4.5) & (a["late"] > 0.40)
    valid = use & pos
    err = (y - t).clip(-1.2, 1.2)
    signs = y[:, None] - d["times"]
    early = (signs > 0.30).all(1)
    late = (signs < -0.30).all(1)
    # El ajuste estima masa acumulada a intervalos de 100 ms, condicionada a que sí haya cruce.
    continuous = (0.5 + (err[:, None] - GRID) / 0.1).clip(0, 1)
    goals = np.column_stack([early, late, err, abs(err), continuous])
    model = {}
    for name, mask, target in [
        ("timing", valid, goals),
        ("cross", use, pos[:, None].astype(float)),
    ]:
        forest = ExtraTreesRegressor(
            n_estimators=96,
            min_samples_leaf=8,
            max_features=0.19,
            max_depth=10,
            n_jobs=1,
            random_state=284,
        )
        forest.fit(x[mask], target[mask] if name == "timing" else target[mask, 0])
        model.update({name + "_" + k: v for k, v in export(forest).items()})
    for i, (h, mask, penalty) in enumerate(
        [
            (d["shape"], valid, 0.32),
            (x, valid & (a["avg"] > 0.65), 0.55),
            (x, valid & a["admitted"], 1.0),
        ]
    ):
        for j, w in enumerate(paired_fit(h, y, t, mask, pairs, penalty, 0.5)):
            model[f"fit{i}_{j}"] = w
    return model


def predict(d, model):
    def forest(name):
        return apply(
            d["x"],
            {
                k[len(name) + 1 :]: v
                for k, v in model.items()
                if k.startswith(name + "_")
            },
        )

    z = forest("timing")
    cross = forest("cross")[:, 0]
    early, late, avg, scale = z[:, :4].T
    survival = z[:, 4:]
    assert (np.diff(survival, axis=1) < 1e-6).all()

    def q(f):
        return -1.05 + 0.1 * ((survival - f + 0.05) / 0.10).clip(0, 1).sum(1)

    median = q(0.5)
    width = q(0.10) - q(0.90)
    coefs = np.column_stack(
        [
            transform(h, [model[f"fit{i}_{j}"] for j in range(3)])
            for i, h in enumerate([d["shape"], d["x"], d["x"]])
        ]
    )
    return np.column_stack(
        [
            cross,
            early,
            late,
            avg,
            scale,
            median,
            width,
            *coefs.T,
            survival[:, 5] - survival[:, 15],
        ]
    )
