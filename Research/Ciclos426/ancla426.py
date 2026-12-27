"""Reloj absoluto auxiliar que conserva la escala diferencial de 418 en desarrollo."""

from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Pesos426.npz"


def variables(x, prev418):
    x = np.asarray(x, dtype=float)
    if x.shape != (len(prev418), 38, 124) or not np.isfinite(x).all():
        raise ValueError("Se esperan perfiles finitos de 38 ventanas y 124 señales")
    items = [v.get("conjunto", v) for v in prev418]
    speed = np.array([a["speed"] for a in items], dtype=float)
    channels = [x[:, :8].mean(1), x[:, 8:25].mean(1), x[:, 25:].mean(1), x.std(1)]
    channels.append(np.array([[r[c] for c in COLUMNS] for r in items], dtype=float))
    table = np.concatenate(channels, 1)
    if not np.isfinite(speed).all() or not np.isfinite(table).all():
        raise ValueError("Salida de 418 no finita")
    return speed, table


def design(x, center, scale):
    return ((x - center) / scale).clip(-4, 4)


@lru_cache(maxsize=1)
def load():
    with np.load(FILE, allow_pickle=False) as f:
        return dict(f)


def estimate(speed, x, p):
    h = design(x, p["center"], p["scale"])
    return speed + p["constant"] + h @ p["w"]


def predict(x, prev418):
    """Segundos desde la retirada para cada toma, condicionados al cruce."""
    return estimate(*variables(x, prev418), load())


def fit(speed, x, t, trios, ridge=500, penalty=1):
    """Estimar el origen con cambio medio nulo entre los extremos de un trío."""
    center = x.mean(0)
    scale = np.maximum(x.std(0), 1e-6)
    h = design(x, center, scale)
    residual = t - speed
    mean = h.mean(0)
    a = h - mean
    d = h[trios[:, 2]] - h[trios[:, 0]]
    k = a.T @ a + ridge * np.eye(a.shape[1]) + penalty * (d.T @ d)
    v = d.mean(0)
    w = np.linalg.solve(k, a.T @ (residual - residual.mean()))
    # Proyección de la solución de mínimos cuadrados en la métrica de la pérdida.
    z = np.linalg.solve(k, v)
    if v @ z > 1e-12:
        w = w - z * ((v @ w) / (v @ z))
    return {
        "center": center,
        "scale": scale,
        "w": w,
        "constant": residual.mean() - mean @ w,
    }


COLUMNS = (
    "event",
    "double",
    "best",
    "utility",
    "scatter",
    "mass",
    "mode",
    "before",
    "stop",
    "raw",
    "min",
    "p8",
    "time",
    "sd",
    "low",
    "median",
    "high",
    "end",
    "d8",
    "ended",
    "at8",
    "endLow",
    "twoClock",
    "twoLong",
    "P0",
    "Ps",
    "Pshort",
    "Plong",
    "longMin",
    "shortMin",
    "stateLow",
    "near",
    "nearLate",
    "nearShort",
    "nearBand",
    "nearTime",
    "nearMass",
    "slopeEnd",
    "spread",
    "gap8",
    "gapEnd",
    "gapSD",
)


def historical():
    import json

    import torch
    from inferir414 import predict as pred418

    torch.set_num_threads(1)
    build = HERE.parents[1] / "build"
    x, t, groups, trios, prev, hands = [], [], [], [], [], set()
    for i, number in enumerate((412, 418, 424)):
        name = build / f"ciclos{number - 4}/velocidad/velocidad{number}.npz"
        with np.load(name, allow_pickle=False) as r:
            assert r["valid"].all() and r["X"].shape == (288, 38, 124)
            assert (r["T"][r["trios"]] == (6.5, 7.5, 8.5)).all()
            assert not hands.intersection(r["seed"])
            hands.update(r["seed"])
            trios.append(i * 288 + r["trios"])
            x.append(r["X"])
            t.append(r["T"])
            groups.append(np.full(288, i))
    prev.extend(pred418(np.concatenate(x)))
    dev = build / "ciclos420"
    source = np.load(dev / "screen.npy", mmap_mode="r")
    ids, truth = [], []
    with (dev / "screen.jsonl").open() as stream:
        for j, line in enumerate(stream):
            a = json.loads(line)
            if not a[0] or a[0] < 5.8 or not a[1]["valid"]:
                continue
            assert a[3] not in hands
            ids.append(j)
            truth.append(a[0])
            prev.append(a[5])
    x.append(source[ids])
    t.append(np.array(truth))
    groups.append(np.full(len(ids), 3))
    return (
        np.concatenate(x),
        prev,
        np.concatenate(t),
        np.concatenate(trios),
        np.concatenate(groups),
    )


def train():
    import json

    x, prev, t, tri, group = historical()
    speed, features = variables(x, prev)
    med = np.array([r.get("conjunto", r)["median"] for r in prev])
    folds = np.empty_like(speed)
    for i in np.unique(group):
        training = group != i
        u = np.cumsum(training) - 1
        train_tri = u[tri[training[tri].all(1)]]
        params = fit(speed[training], features[training], t[training], train_tri)
        folds[~training] = estimate(speed[~training], features[~training], params)
    data = {}
    for k, v in (
        ("mediana418", med),
        ("conOrigen", folds),
        ("mezcla20", 0.8 * med + 0.2 * folds),
    ):
        d = v[tri[:, 2]] - v[tri[:, 0]]
        data[k] = {
            "separation": float(d.mean()),
            "differenceError": float(abs(d - 2).mean()),
            "ordered": int((np.diff(v[tri], axis=1) > 0).all(1).sum()),
            "maeSpeed": float(abs(v[group < 3] - t[group < 3]).mean()),
            "maeOther": float(abs(v[group == 3] - t[group == 3]).mean()),
        }
    data["speed418"] = float((speed[tri[:, 2]] - speed[tri[:, 0]]).mean())
    data["n"] = len(t)
    params = fit(speed, features, t, tri)
    y = estimate(speed, features, params)
    assert abs(float((y[tri[:, 2]] - y[tri[:, 0]]).mean()) - data["speed418"]) < 1e-9
    np.savez(FILE, **params)
    (HERE / "Ancla426.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )
    print(data)


if __name__ == "__main__":
    train()
