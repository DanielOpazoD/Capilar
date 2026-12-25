"""Experimento aparte. La cola puede confirmar una propuesta anterior sin cambiar su valor."""

import json

import numpy as np
from canales547 import quality
from decision556 import export, route
from nivel552 import IX, T

from camara558 import bank, store
from decision561 import danger, decide
from densidad561 import ALL
from optica559 import load
from paneles558 import HERE, NEW, WORK
from secuencia560 import setdata


def delta(s):
    _, anchor, m = load(s)
    kk = np.flatnonzero(T >= 4.0)
    t = T[kk]
    with np.load(store(s)) as f:
        x = f["x"][:, IX[kk]]
        raw = f["raw"][:, IX[kk]]
        xy = f["xy"][:, kk]
    tissue = 22 * np.log(raw[:, :, :, :3].clip(7))
    shaft = 22 * np.log(x[:, :, 75:99].reshape(len(x), len(t), 8, 3).clip(7))
    q = quality(raw[:, :, :, :3]).min(-1) * raw[:, :, :, 3] * anchor[:, None, :, 2]
    core = anchor[:, None, :, 0] * anchor[:, None, :, 1]
    return tissue, shaft, q, core, xy


def features(group):
    d = setdata(group)
    samples = [delta(s) for s in ALL[group]]
    rgb, shaft, q, core, xy = [np.concatenate(a) for a in zip(*samples)]
    h = (
        np.searchsorted(T[T >= 4], np.minimum(10, 10 + d["dt"]) + 1e-5, side="right")
        - 1
    ).clip(min=0)
    length = min(26, rgb.shape[1])
    indices = np.maximum(0, h[:, None] - np.arange(length))

    def inv(x):
        return x[np.arange(len(q))[:, None], indices]

    rgb, shaft, xy = map(inv, (rgb, shaft, xy))
    q = inv(q)
    ft = []
    for step in [2, 5, 8, 11, 16, 20, 24]:
        # Promedios por ventana en cada punto antes de combinar zonas.
        width = 2 if step < 5 else 3

        def difference(x):
            return x[:, :width].mean(1) - x[:, step : step + width].mean(1)

        a = difference(rgb)
        b = difference(shaft)
        m = q[:, : step + width].min(1)
        f = b[:, :, 2] - b[:, :, 1]
        v = a[:, :, 2] - a[:, :, 1]
        z = v - np.median(f, 1)[:, None]

        def avg(x):
            return (x * m).sum(1) / m.sum(1).clip(0.01)

        def sd(x):
            return np.sqrt(avg((x - avg(x)[:, None]) ** 2))

        def focused(x):
            w = m * core[:, 0]
            return (x * w).sum(1) / w.sum(1).clip(0.01)

        ft.extend(
            [
                avg(v),
                focused(v),
                avg(z),
                focused(z),
                sd(v),
                avg(abs(v)),
                avg(v > 0.025),
                avg(z > 0.025),
                avg(z < -0.025),
                avg(z) / (sd(v) + 0.02),
                np.median(f, 1),
                f.std(1),
                avg(a[:, :, 0] - a[:, :, 1]),
                sd(a[:, :, 0] - a[:, :, 1]),
                avg(a[:, :, 2] - a[:, :, 0]),
                avg(np.linalg.norm(difference(xy), axis=2)),
            ]
        )
        for i in range(3):
            ft.extend(
                [
                    avg(a[:, :, i]),
                    sd(a[:, :, i]),
                    np.median(b[:, :, i], 1),
                    avg(a[:, :, i]) - np.median(b[:, :, i], 1),
                ]
            )
    return np.column_stack(ft).astype("f")


def learn():
    from sklearn.ensemble import ExtraTreesClassifier

    x = features("forma")
    y = []
    for s in ALL["forma"]:
        r = json.loads((bank(s) / f"meta/{s}.json").read_text())
        y.extend([int(a["T"] is not None and a["T"] <= 8.0) for a in r])
    model = ExtraTreesClassifier(
        n_estimators=256,
        max_depth=9,
        min_samples_leaf=4,
        max_features=0.3,
        n_jobs=3,
        class_weight="balanced",
        random_state=56220,
    )
    # Incluir los cruces fuera de plazo como negativos. Conservar también controles nulos.
    model.fit(x, y)
    w = export(model)
    np.testing.assert_allclose(route(x, w), model.predict_proba(x)[:, 1], atol=1e-10)
    np.savez_compressed(HERE / "Cola562.npz", **w)


def indices(group, e):
    with np.load(HERE / "Cola562.npz", allow_pickle=False) as f:
        prob = route(features(group), dict(f))
    a = decide(e)
    t = a["estimate"]
    # Se exige concordancia temporal y espacial antes de considerar la cola.
    valid = (
        e["tracked"]
        & (e["blood"] > 0.9)
        & (e["event"] > 0.75)
        & (e["mass"] > 0.15)
        & (e["contact"] > 0.58)
        & (e["zones"] >= 4)
        & (e["spreadForecast"] < 0.60)
        & (t >= 3.0)
        & (t <= 7.50)
    )
    joint = 0.58 * prob + 0.27 * a["score"] + 0.15 * np.exp(-abs(e["clock"] - t))
    return t, valid, prob, joint


def fit():
    assert not (HERE / "Sello562.json").exists()
    learn()
    report = []
    for name in ("ajuste", "margen"):
        with np.load(WORK / f"ev-{name}-8.npz", allow_pickle=False) as f:
            e = dict(f)
        t, valid, p, s = indices(name, e)
        bad = danger(e, t)
        top = float(s[valid & bad].max(initial=0))
        report.append(
            dict(
                panel=name,
                n=len(t),
                maximoPeligro=top,
                precisosSobreMaximo=int((valid & ~bad & (s > top)).sum()),
            )
        )
    cfg = dict(
        desarrollo=report,
        corte=max(0.70, max(r["maximoPeligro"] for r in report) + 0.015),
    )
    (HERE / "Retardo562.json").write_text(json.dumps(cfg, indent=2) + "\n")
    print(cfg, flush=True)


def test(name, e):
    assert name in NEW
    cfg = json.loads((HERE / "Retardo562.json").read_text())
    t, valid, p, s = indices(name, e)
    return dict(
        post=np.where(valid & (s > cfg["corte"]), t, np.nan), votePost=s, tailPost=p
    )


if __name__ == "__main__":
    fit()
