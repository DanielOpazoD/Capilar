"""Riesgo retrospectivo de que el vídeo oculte la diferencia hasta el cruce."""

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WEIGHTS = HERE / "Pesos417.npz"


def features(x):
    """Contraste zonal, irregularidad y escalones en tres ventanas fijas."""
    x = np.asarray(x, float)
    if x.ndim != 3 or x.shape[1:] != (38, 124) or not np.isfinite(x).all():
        raise ValueError("Se esperan perfiles finitos N × 38 × 124")
    out = []
    for t in (slice(0, 14), slice(14, 26), slice(26, 38)):
        z = x[:, t, 36:49]
        q = x[:, t, 72:77]
        out.extend(q.mean(1).T)
        out.extend(q.std(1).T)
        # Las diferencias entre anclas atenúan los saltos comunes de exposición.
        for a in (z, z - z.mean(2, keepdims=True), x[:, t, 80:93]):
            d = np.diff(a, axis=1)
            m = np.mean(abs(d), axis=(1, 2))
            out.extend(
                [
                    np.mean(a.std(2), axis=1),
                    m,
                    np.mean(abs(np.diff(d, axis=1)), axis=(1, 2)) / (m + 0.001),
                    np.mean(abs(d) < 0.001, axis=(1, 2)),
                    np.mean(abs(d) < 0.01, axis=(1, 2)),
                    np.mean(np.max(abs(d), axis=1), axis=1) / (m + 0.001),
                    np.mean(d[:, :-1] * d[:, 1:] < 0, axis=(1, 2)),
                    np.mean(abs(d.mean(2)), axis=1) / (m + 0.001),
                ]
            )
    return np.stack(out, axis=1)


def sigmoid(a):
    return 1.0 / (1.0 + np.exp(-np.clip(a, -50, 50)))


def score(x):
    """Una probabilidad por perfil completo. Sin seguimiento, riesgo máximo."""
    f = features(x)
    with np.load(WEIGHTS, allow_pickle=False) as p:
        a = ((f - p["mean"]) / p["scale"]).clip(-4, 4) @ p["weights"]
        prob = sigmoid(p["offset"] + p["slope"] * a)
    return np.where(np.any(np.asarray(x)[:, :, 36:49] != 0, axis=(1, 2)), prob, 1.0)


def targets(rows, path):
    """Etiquetas de pares. Las tomas nulas se excluyen de la tarea supervisada."""
    y = np.full(len(rows), -1)
    idx = {r["key"]: i for i, r in enumerate(rows)}
    assert len(idx) == len(rows)
    for pair in json.loads(path.read_text())["pairs"]:
        i, j = idx[pair["key"]], idx[pair["control"]]
        assert y[i] == y[j] == -1
        assert rows[i]["case"] == "llega" and rows[j]["case"] == "detenida"
        assert rows[i]["sibling"] == rows[j]["key"]
        for field in ("seed", "crf"):
            assert rows[i][field] == rows[j][field] == pair[field]
        y[i] = y[j] = int(pair["sameThroughT90"])
    assert np.array_equal(y < 0, [r["case"] == "nula" for r in rows])
    return y


def opposites(rows, y, indices):
    """Tomas del mismo RGB con pérdida en una sola de las codificaciones."""
    groups = {}
    for i in indices:
        groups.setdefault(rows[i]["feed"], []).append(i)
    pairs = []
    for group in groups.values():
        i, j = group
        assert {rows[i]["crf"], rows[j]["crf"]} == {18, 28}
        assert all(rows[i][k] == rows[j][k] for k in ("case", "family", "seed", "raw"))
        if y[i] != y[j]:
            pairs.append((i, j) if y[i] > y[j] else (j, i))
    return np.asarray(pairs, dtype=int).reshape(-1, 2).T


def logistic(x, y, ridge, monotone=False, extra=None):
    from scipy.optimize import minimize

    z = np.column_stack((np.ones(len(x)), x))
    if extra is not None:
        z = np.vstack((z, np.column_stack((np.zeros(len(extra)), extra))))
        y = np.r_[y, np.ones(len(extra))]

    def loss(w):
        a = z @ w
        cost = (np.logaddexp(0, a) - a * y).sum() + 0.5 * ridge * (w[1:] @ w[1:])
        grad = z.T @ (sigmoid(a) - y) + np.r_[0.0, ridge * w[1:]]
        return cost, grad

    fit = minimize(
        loss,
        np.zeros(z.shape[1]),
        method="L-BFGS-B",
        jac=True,
        bounds=None if not monotone else [(None, None), (0.0, None)],
    )
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x


def train():
    import banco400
    import banco406
    from datos408 import W

    a, b = banco400.read(), banco406.read()
    rows = a + b
    x = np.load(W / "screen.npy", allow_pickle=False)
    assert x.shape == (len(rows), 38, 124) and len(a) == len(b) == 960
    assert all(r["m"]["valid"] for r in rows)
    y = np.r_[
        targets(a, HERE.parent / "Ciclos396/Pixeles400b.json"),
        targets(b, HERE.parent / "Ciclos402/Pixeles406b.json"),
    ]
    seeds = np.array([r["seed"] for r in rows])
    ids = np.unique(seeds[len(a) :])
    cal = np.random.default_rng(417).choice(ids, 16, replace=False)
    train_ids = (~np.isin(seeds, cal)) & (y >= 0)
    calib = np.isin(seeds, cal) & (y >= 0)
    assert not set(seeds[train_ids]) & set(seeds[calib])
    assert not {r["feed"] for r, ok in zip(rows, train_ids) if ok} & {
        r["feed"] for r, ok in zip(rows, calib) if ok
    }
    i, j = opposites(
        rows, y, np.flatnonzero(train_ids & (np.arange(len(rows)) >= len(a)))
    )
    f = features(x)
    mean = f[train_ids].mean(0)
    scale = f[train_ids].std(0).clip(0.0001)
    z = ((f - mean) / scale).clip(-4, 4)
    weights = logistic(z[train_ids], y[train_ids], 80.0, extra=z[i] - z[j])[1:]
    offset, slope = logistic(
        (z[calib] @ weights)[:, None], y[calib], 1.0, monotone=True
    )
    np.savez(
        WEIGHTS,
        weights=weights,
        mean=mean,
        scale=scale,
        offset=offset,
        slope=slope,
        calibrationSeeds=cal,
        paired=len(i),
        trainSize=train_ids.sum(),
        calibrationSize=calib.sum(),
        positives=y[train_ids].sum(),
        calibrationPositives=y[calib].sum(),
    )
    print(
        "Manos en entrenamiento y calibración",
        len(np.unique(seeds[train_ids])),
        len(cal),
    )
    print("Contrastes pareados", len(i), "Intercepto y pendiente", offset, slope)


if __name__ == "__main__":
    train()
