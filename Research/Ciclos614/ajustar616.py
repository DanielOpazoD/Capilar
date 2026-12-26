"""Calibración sobre grupos ya abiertos de 608. Se impide usar réplicas nuevas."""

import json

import numpy as np
from decision611 import decide

from combinar616 import combine, predictors
from inferir616 import CHECK, FIT, HERE, PRIOR, WORK


def read(name):
    if name not in FIT + CHECK:
        raise ValueError("Solo se aceptan las series previas")
    with np.load(PRIOR / f"{name}_607.npz") as a:
        t, s, v = a["t"], a["score"], a["valid"]
    with np.load(PRIOR / f"{name}_indicadores.npz") as a:
        old = dict(a)
    with np.load(WORK / f"{name}_616.npz") as a:
        new = dict(a)
    meta = json.loads((PRIOR / f"{name}.json").read_text())
    y = np.array([x["verdad"] or 0.0 for x in meta])
    return t, s, v, old, new, y, meta


def data(name):
    if name not in FIT:
        raise ValueError("Familia reservada")
    t, s, v, o, n, y, _ = read(name)
    base, clocks, evidence = predictors(t, s, o, n)
    return [x[v] for x in (base, clocks, evidence, y)]


def train():
    from scipy.optimize import least_squares
    from sklearn.linear_model import LogisticRegression

    b, c, x, y = map(np.concatenate, zip(*(data(k) for k in FIT)))
    # Pérdida robusta en segundos. Limitar el radio de corrección sobre 612R.
    p = (y > 0) & (b > 0) & (b <= 8)

    def loss(beta):
        return np.r_[c[p] @ beta + b[p] - y[p], 0.4 * beta]

    beta = least_squares(loss, np.zeros(c.shape[1]), loss="soft_l1", f_scale=0.06).x
    pred = b + (c @ beta).clip(-0.25, 0.25)
    ok = (y > 0) & (abs(pred - y) < 0.5) & (pred > 0) & (pred <= 8)
    mean = x.mean(0)
    std = x.std(0).clip(min=0.0001)
    model = LogisticRegression(alpha=4, max_iter=1200).fit(
        ((x - mean) / std).clip(-6, 6), ok
    )
    w = {
        "clock": beta.tolist(),
        "center": mean.tolist(),
        "std": std.tolist(),
        "classifier": model.coef_[0].tolist(),
        "bias": float(model.intercept_[0]),
    }
    (HERE / "Pesos616.json").write_text(json.dumps(w, indent=2, allow_nan=False) + "\n")
    return w


def report(w):
    for k in FIT + CHECK:
        t, s, v, o, n, y, _ = read(k)
        b = decide(t, s, v, o, "612R")
        d, r = combine(t, s, o, n, w)
        pos = y > 0
        got = np.isfinite(b)
        add = v & ~got & (d > 0) & (d <= 8)
        print(
            k,
            "MAE 612R, combinado, nuevo",
            [
                round(abs(x[pos & got] - y[pos & got]).mean(), 4)
                if (pos & got).any()
                else None
                for x in (b, d, n["t"])
            ],
        )
        for field, q in (("conf", r), ("support", n["support"]), ("worst", n["worst"])):
            m = q[add & ~pos].max()
            print(
                field,
                round(m, 3),
                int(np.sum(add & pos & (q > m))),
                "solapamiento",
                np.round(np.percentile(q[add & pos], [80, 95, 99]), 3),
            )
        print(
            "cambios",
            [
                (int(np.sum(g & pos)), int(np.sum(g & ~pos)))
                for g in [
                    got & (r < -0.5),
                    got & (r < 0.0),
                    got & (n["mixed"] > 1.5),
                    add & (r > 2.0),
                    add & (r > 2.5),
                    add & (r > 3.0),
                    add & (r > 4.0),
                ]
            ],
        )


if __name__ == "__main__":
    report(train())
