"""Calibración en series publicadas. La réplica 627 queda excluida."""

import json

import numpy as np

from fusion625 import estimate, predictors
from referencia625 import CHECK, FIT, HERE, OLD, WORK


def read(bank):
    if bank not in FIT + CHECK:
        raise ValueError("Se requieren las series de desarrollo anteriores")
    rows = json.loads((OLD / f"{bank}.json").read_bytes())
    with np.load(WORK / f"{bank}_ref625.npz") as r:
        a = dict(r)
    with np.load(WORK / f"{bank}_625.npz") as r:
        f = dict(r)
    y = np.array([x["verdad"] or 0 for x in rows])
    return a, f, y, rows


def load(bank):
    if bank not in FIT:
        raise ValueError("Serie excluida del ajuste")
    a, f, y, _rows = read(bank)
    v = a["v"] & f["ok"] & np.isfinite(a["clock"])
    # Cada versión del par recibe medio peso antes del filtro de calidad.
    mass = np.full(len(v), 0.5 if bank.startswith(("luz", "tono")) else 1.0)
    return [arr[v] for arr in (*predictors(a, f), y, mass)]


def train():
    from scipy.optimize import least_squares
    from sklearn.linear_model import LogisticRegression

    t, r, x, y, mass = map(np.concatenate, zip(*(load(k) for k in FIT)))
    positive = y > 0

    def loss(beta):
        # Aplicar la masa a la pérdida robusta, también en las colas.
        raw = t[positive] + r[positive] @ beta - y[positive]
        err = raw * np.sqrt(2 * mass[positive] / (np.hypot(1, raw / 0.08) + 1))
        return np.r_[err, 0.5 * beta]

    beta = least_squares(loss, np.zeros(r.shape[1]), max_nfev=150).x
    u = t + (r @ beta).clip(-0.35, 0.35)
    correct = positive & (abs(u - y) < 0.50) & (u > 0) & (u <= 8)
    center = np.average(x, axis=0, weights=mass)
    scale = np.sqrt(np.average((x - center) ** 2, axis=0, weights=mass)).clip(
        min=0.0001
    )
    reg = LogisticRegression(alpha=6, max_iter=1500).fit(
        ((x - center) / scale).clip(-5, 5), correct, sample_weight=mass
    )
    w = {
        "beta": beta.tolist(),
        "mean": center.tolist(),
        "scale": scale.tolist(),
        "logit": reg.coef_[0].tolist(),
        "intercept": float(reg.intercept_[0]),
    }
    (HERE / "Pesos625.json").write_text(json.dumps(w, indent=2, allow_nan=False) + "\n")
    return w


def check(w):
    for k in FIT + CHECK:
        a, f, y, _rows = read(k)
        d, r = estimate(a, f, w)
        pos = y > 0
        b = np.isfinite(a["b"])
        m = pos & b
        add = a["v"] & f["ok"] & ~b & np.isfinite(a["clock"]) & (d > 0) & (d <= 8)
        print(
            k,
            "MAE",
            [round(float(abs(t[m] - y[m]).mean()), 4) for t in [a["b"], f["t"], d]],
            "veto",
            [
                (int((q & pos).sum()), int((q & ~pos).sum()))
                for q in (b & (r < -0.5), b & (r < 0), b & (d > 8))
            ],
        )
        for name, s in (("rank", r), ("score", f["score"]), ("worst", f["worst"])):
            mx = s[add & ~pos].max()
            print(
                name,
                round(float(mx), 2),
                int(np.sum(add & pos & (s > mx))),
                np.round(np.percentile(s[add & pos], [70, 90, 99]), 2),
            )


if __name__ == "__main__":
    check(train())
