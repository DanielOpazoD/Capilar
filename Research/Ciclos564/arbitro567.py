"""Decisión en una toma. No se usan el tipo de archivo, su par, el panel ni la semilla en inferencia."""

import json
from functools import lru_cache

import numpy as np
from decision556 import export, route

from banco565 import USED
from lotes564 import HERE, WORK

TRAIN = ["inicial", "ajuste"]
CAL = ["margen", "adicional"]


def data(name):
    assert name in TRAIN + CAL
    with np.load(WORK / f"{name}.npz") as d:
        e = {k: d[k] for k in d if k != "x"}
    with np.load(WORK / f"red-{name}.npz") as f:
        e.update(dict(f))
    return e


def join(items):
    return {k: np.concatenate([v[k] for v in items]) for k in items[0]}


def timing(e):
    keys = [
        "tiempo",
        "esperanza",
        "mediana",
        "tiempoSD",
        "esperanzaSD",
        "sd",
        "error",
        "concentracion",
        "tiempoD4",
        "tiempoD10",
        "esperanzaD6",
        "nivel",
        "velocidad",
        "restante",
        "cruce",
        "cruceD6",
        "pausa",
        "forecast",
        "clock",
        "estimate",
        "ref_time",
        "red_time",
        "fal_time",
        "fraction",
        "rate",
        "sigma",
        "spreadForecast",
        "flow",
    ]
    for k in range(4):
        keys.extend([f"tiempo{k}", f"esperanza{k}"])
    return np.column_stack([e[k] for k in keys]).astype("f")


def save_regression(model):
    out = {k: [] for k in ["start", "left", "right", "column", "split", "value"]}
    for tree in model.estimators_:
        t = tree.tree_
        n = len(out["value"])
        out["start"].append(n)
        for k, a in [("left", t.children_left), ("right", t.children_right)]:
            out[k].extend(np.where(a < 0, -1, n + a))
        out["column"].extend(np.maximum(t.feature, 0))
        out["split"].extend(t.threshold)
        out["value"].extend(t.value[:, 0, 0])
    return {k: np.asarray(a) for k, a in out.items()}


def fit_time(x, y):
    from sklearn.ensemble import ExtraTreesRegressor

    m = ExtraTreesRegressor(
        n_estimators=180,
        min_samples_leaf=5,
        max_depth=10,
        max_features=0.48,
        random_state=5678,
        n_jobs=3,
    )
    m.fit(x, y)
    r = save_regression(m)
    np.testing.assert_allclose(m.predict(x), route(x, r), atol=1e-6)
    return r


def combine(t, p):
    return 0.66 * p + 0.17 * t[:, 0] + 0.17 * t[:, 1]


def evidence(e, time):
    # Los cortes anteriores están dentro de la misma toma. Todas las columnas
    # se enumeran de forma explícita incluso si se dispone del desenlace al ajustar.
    keys = [
        "evento",
        "cruce",
        "confirmado",
        "error",
        "velocidad",
        "restante",
        "pausa",
        "concentracion",
        "sd",
        "nivel",
        "cruceSD",
        "confirmadoSD",
        "pausaSD",
        "tiempoSD",
    ]
    for j in range(4):
        keys.extend(
            k + str(j)
            for k in [
                "cruce",
                "confirmado",
                "pausa",
                "velocidad",
                "restante",
                "concentracion",
            ]
        )
    for j in (1, 2, 4, 6, 10):
        keys.extend(
            k + "D" + str(j)
            for k in ["cruce", "confirmado", "nivel", "restante", "tiempo", "velocidad"]
        )
    columns = [e[k] for k in (*USED, *keys)]
    columns.extend([time, e["end"] - time])
    columns.extend(
        abs(e[k] - time)
        for k in (
            "estimate",
            "clock",
            "forecast",
            "tiempo",
            "esperanza",
            "mediana",
            "red_time",
        )
    )
    return np.column_stack(columns).astype("f")


def fit(e):
    from sklearn.ensemble import ExtraTreesClassifier
    from sklearn.model_selection import GroupKFold

    # La duración hipotética de los controles no ajusta la regresión.
    take = ~e["control"] & e["anatomy"]
    x = timing(e)
    t = np.empty(len(x))
    for train, test in GroupKFold(n_splits=5).split(x, groups=e["seed"]):
        ix = train[take[train]]
        m = fit_time(x[ix], e["y"][ix])
        t[test] = combine(x[test], route(x[test], m))
    label = e["visible"] & e["anatomy"] & (abs(t - e["y"]) < 0.5)
    reg = fit_time(x[take], e["y"][take])
    z = evidence(e, t)
    out = []
    for j, goal in enumerate([label, e["visible"] & e["anatomy"]]):
        model = ExtraTreesClassifier(
            n_estimators=240,
            max_depth=10,
            min_samples_leaf=5,
            max_features=0.25,
            random_state=56710 + j,
            n_jobs=3,
        )
        model.fit(z, goal, sample_weight=np.where(e["case"] == "nula", 0.2, 1.0))
        clf = export(model)
        np.testing.assert_allclose(
            route(z, clf), model.predict_proba(z)[:, 1], atol=1e-6
        )
        out.append(clf)
    return reg, *out


def classify(e, models):
    reg, acc, actual = models
    x = timing(e)
    t = combine(x, route(x, reg))
    z = evidence(e, t)
    success = route(z, acc)
    arrival = route(z, actual)
    score = (
        0.45 * success + 0.28 * arrival + 0.15 * e["cruce"] + 0.12 * e["confirmation"]
    )
    # Exigir captura del blanco, consistencia espacial, blanqueamiento,
    # tiempo disponible y apoyo de más de un estimador.
    gate = (
        e["tracked"]
        & (e["contact"] > 0.58)
        & (e["zones"] >= 4)
        & (e["mass"] > 0.15)
        & (e["evento"] > 0.85)
        & (e["event"] > 0.65)
        & (t >= 0.6)
        & (t < e["end"] - 0.12)
        & (e["pausa"] < 0.4)
        & (e["cruce"] > 0.55)
        & (abs(t - e["tiempo"]) < 0.85)
        & (e["tiempoSD"] < 0.72)
    )
    return dict(
        time568=t, confidence=score, eligible568=gate, success=success, arrival=arrival
    )


def calibration(e, out):
    t = out["time568"]
    score = out["confidence"]
    gate = out["eligible568"]
    bad = ~e["visible"] | ~e["anatomy"] | (abs(t - e["y"]) >= 0.5)
    slow = t >= 5.5
    rows = []
    for band in (~slow, slow):
        use = gate & band
        rows.append(
            dict(
                preliminares=int(use.sum()),
                errores=int((bad & use).sum()),
                maximo=float(score[bad & use].max(initial=0)),
                mejor=float(score[~bad & use].max(initial=0)),
            )
        )
    return rows


def save():
    assert not (HERE / "Sello568.json").exists()
    dev = join([data(k) for k in TRAIN])
    models = fit(dev)
    for key, model in zip(["Tiempo", "Acierto", "Llegada"], models, strict=True):
        np.savez_compressed(HERE / f"{key}567.npz", **model)
    info = {}
    for name in CAL:
        e = data(name)
        out = classify(e, models)
        info[name] = calibration(e, out)
    cuts = [
        max(0.66, max(v[i]["maximo"] for v in info.values()) + 0.015) for i in range(2)
    ]
    report = dict(ajuste=TRAIN, calibracion=info, umbral=cuts)
    (HERE / "Ajuste567.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report, flush=True)
    for k in TRAIN + CAL:
        e = data(k)
        out = decide(e)
        slow = e["visible"] & (e["y"] >= 6)
        print(
            k,
            "lentos",
            slow.sum(),
            "MAE",
            [
                (n, round(float(abs(x[slow] - e["y"][slow]).mean()), 3))
                for n, x in [
                    ("562", e["estimate"]),
                    ("566", e["tiempo"]),
                    ("568", out["time568"]),
                ]
            ],
            "emitidos",
            np.isfinite(out["pred568"]).sum(),
            "lentos",
            np.isfinite(out["pred568"][slow]).sum(),
            flush=True,
        )


@lru_cache(None)
def params():
    cols = []
    for name in ["Tiempo", "Acierto", "Llegada"]:
        with np.load(HERE / f"{name}567.npz", allow_pickle=False) as f:
            cols.append(dict(f))
    return cols, json.loads((HERE / "Ajuste567.json").read_text())["umbral"]


def decide(e):
    models, cuts = params()
    a = classify(e, models)
    threshold = np.where(a["time568"] >= 5.5, cuts[1], cuts[0])
    a["pred568"] = np.where(
        a["eligible568"] & (a["confidence"] > threshold), a["time568"], np.nan
    )
    return a


if __name__ == "__main__":
    save()
