"""Ajustar el ensamblaje con series antiguas. Las familias de 612 no participan."""

import json
from pathlib import Path

import numpy as np
from decision605 import cached
from decision607 import score607

from auditar610 import DEV, FIT, PREV, WORK
from decision611 import correction, table

HERE = Path(__file__).resolve().parent


def load(name):
    if name not in FIT + DEV:
        raise ValueError("Serie ajena al desarrollo")
    a = cached(name)
    t, s, valid = score607(*a, np.load(PREV / (name + "_par.npy")))
    with np.load(WORK / (name + "_indicadores.npz")) as file:
        f = dict(file)
    rows = json.loads((PREV / (name + ".json")).read_text())
    y = np.array([row["verdad"] or 0.0 for row in rows])
    return t, s, valid, f, y


def fit():
    from scipy.optimize import least_squares
    from sklearn.linear_model import LogisticRegression

    data = []
    for k in FIT:
        t, s, v, f, y = load(k)
        x, r = table(t, s, f)
        data.append([a[v] for a in [x, r, t, y]])
    x, r, t, y = map(np.concatenate, zip(*data))
    pos = (y > 0) & (abs(y - t) < 1.2)

    def loss(beta):
        return np.r_[r[pos] @ beta + t[pos] - y[pos], 0.7 * beta]

    coeff = least_squares(loss, np.zeros(r.shape[1]), loss="soft_l1", f_scale=0.075).x
    actual = t + (r @ coeff).clip(-0.35, 0.35)
    good = (y > 0) & (abs(y - actual) < 0.5) & (actual > 0) & (actual <= 8)
    center = x.mean(0)
    scale = x.std(0).clip(min=1e-5)
    model = LogisticRegression(C=0.3, max_iter=1000).fit((x - center) / scale, good)
    w = {
        "center": center.tolist(),
        "scale": scale.tolist(),
        "classifier": model.coef_[0].tolist(),
        "intercept": float(model.intercept_[0]),
        "regression": coeff.tolist(),
    }
    (HERE / "Ajuste611.json").write_text(
        json.dumps(w, indent=2, allow_nan=False) + "\n"
    )
    return w


def report(w):
    for k in DEV:
        t, s, valid, f, y = load(k)
        tc, rank = correction(t, s, f, w)
        base = valid & (s > 0.58)
        eligible = valid & ~base & (tc > 0) & (tc <= 8)
        old = base & (y > 0)
        print(
            k,
            "cifras",
            old.sum(),
            "MAE actual, ajustado, red, fase, color",
            np.round(
                [
                    abs(d[old] - y[old]).mean()
                    for d in [t, tc, f["time"], f["path"], f["color"]]
                ],
                4,
            ),
        )
        for name, a in [("apoyo", rank), ("red", f["score"]), ("min", f["minscore"])]:
            print(
                name,
                "máx negativa en rescate",
                round(a[eligible & (y == 0)].max(), 3),
                "rescates por encima del máximo",
                int(np.sum(eligible & (a > a[eligible & (y == 0)].max()))),
            )
        print("corte, rescate llega, control, veta llega, control")
        for cut in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]:
            rescue = eligible & (rank > cut)
            veto = base & (rank < (-cut / 2))
            print(
                cut,
                sum(rescue & (y > 0)),
                sum(rescue & (y == 0)),
                sum(veto & (y > 0)),
                sum(veto & (y == 0)),
            )


if __name__ == "__main__":
    report(fit())
