"""562R. Lectura conjunta de tres prefijos del mismo archivo, máximo 8 s."""

import json

import numpy as np
from decision556 import export, route

from decision561 import danger, decide, safety
from paneles558 import HERE, WORK
from secuencia560 import CUTS


def development(name):
    paths = [
        WORK
        / (
            ("epoca" + (str(k) if k != 8 else "") + ".npz")
            if name == "epoca"
            else f"ev-{name}-{k}.npz"
        )
        for k in CUTS
    ]
    e = []
    for p in paths:
        with np.load(p, allow_pickle=False) as f:
            e.append(dict(f))
    return e


def design(seq):
    # Solo información observada. No se pasan condiciones de simulación, semilla ni códec.
    fs = []
    keys = [
        "clock",
        "forecast",
        "meanForecast",
        "raw556",
        "ref_time",
        "rg_time",
        "red_time",
        "fal_time",
        "level",
        "fraction",
        "resid",
        "remaining",
        "speed",
        "rate",
        "sigma",
        "rangeForecast",
        "spread",
        "spreadForecast",
        "unc",
        "change8",
        "shift8",
        "gain8",
        "progress8",
        "rg_rise",
        "ref_rise",
        "red_rise",
        "arm1",
        "time2",
        "time3",
    ]
    for d in seq:
        fs.extend([d[k] for k in keys])
        fs.append(decide(d)["estimate"])
    for a, b in zip(seq, seq[1:]):
        fs.extend(
            [
                b[k] - a[k]
                for k in [
                    "clock",
                    "forecast",
                    "raw556",
                    "ref_time",
                    "red_time",
                    "fraction",
                    "level",
                ]
            ]
        )
    return np.column_stack(fs).astype("f")


def progress(seq):
    keys = [
        "confirmation",
        "hit",
        "cross",
        "stall",
        "due",
        "spreadCross",
        "earlier4",
        "gain4",
        "flow",
        "noise",
        "red_odds",
        "rg_odds",
        "ref_odds",
        "red_rise",
        "ref_rise",
        "d2_corrected",
        "d1_corrected",
        "d2_core",
        "d1_core",
        "d2_bothRise",
        "d1_bothRise",
        "coherence",
        "dispersal",
        "tail",
        "opposite",
        "red_err",
        "ref_err",
        "rg_noise",
        "d1_shaftSD",
    ]
    fs = [d[k] for d in seq for k in keys]
    for past in seq[:2]:
        fs.extend([seq[2][k] - past[k] for k in keys[:8]])
    return np.column_stack(fs).astype("f")


def export_time(forest):
    # Copia numérica del formato de árboles de la rama 556 para promedios de regresión.
    out = {k: [] for k in ["start", "left", "right", "column", "split", "value"]}
    for tree in forest.estimators_:
        t = tree.tree_
        n = len(out["column"])
        out["start"].append(n)
        out["left"].extend(np.where(t.children_left < 0, -1, t.children_left + n))
        out["right"].extend(np.where(t.children_right < 0, -1, t.children_right + n))
        out["column"].extend(np.maximum(t.feature, 0))
        out["split"].extend(t.threshold)
        out["value"].extend(t.value[:, 0, 0])
    return out


def learn():
    from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor

    x = []
    p = []
    y = []
    for name in ("ajuste", "epoca"):
        seq = development(name)
        x.append(design(seq))
        p.append(progress(seq))
        y.append(seq[-1]["y"])
    x = np.concatenate(x)
    p = np.concatenate(p)
    y = np.concatenate(y)
    i = np.arange(len(x)) % 9
    take = i < 6
    goal = np.repeat(y[::9], 9)
    assert np.all(goal > 0) and np.all(y[i >= 3] == 0)
    # Para los gemelos detenidos la duración potencial solo se usa como objetivo auxiliar.
    weight = np.where(goal < 2.5, 0.30, 1.0)
    forest = ExtraTreesRegressor(
        n_estimators=320,
        min_samples_leaf=4,
        max_depth=9,
        max_features=0.33,
        n_jobs=3,
        random_state=56227,
    )
    forest.fit(x[take], goal[take], sample_weight=weight[take])
    model = export_time(forest)
    np.testing.assert_allclose(route(x, model), forest.predict(x), atol=1e-9)
    np.savez_compressed(HERE / "TiempoR562.npz", **model)
    valid = take & (goal <= 8.0)
    f = ExtraTreesClassifier(
        n_estimators=256,
        max_depth=9,
        min_samples_leaf=4,
        max_features=0.32,
        n_jobs=3,
        random_state=56228,
    )
    f.fit(p[valid], (y[valid] > 0).astype(int), sample_weight=weight[valid])
    np.savez_compressed(HERE / "CursoR562.npz", **export(f))


def assess(seq):
    e = seq[-1]
    with np.load(HERE / "TiempoR562.npz", allow_pickle=False) as f:
        t = route(design(seq), dict(f))
    with np.load(HERE / "CursoR562.npz", allow_pickle=False) as f:
        prob = route(progress(seq), dict(f))
    a = decide(e)
    t = 0.7 * t + 0.3 * a["estimate"]
    score = 0.5 * prob + 0.25 * a["score"] + 0.25 * e["confirmation"]
    ok = (
        safety(e, t)
        & (abs(e["forecast"] - t) < 1.2)
        & (abs(e["clock"] - t) < 1.2)
        & (abs(e["forecast"] - seq[1]["forecast"]) < 0.65)
    )
    return dict(memory=t, rankR=score, okR=ok, voteR=prob)


def fit():
    assert not (HERE / "SelloR562.json").exists()
    learn()
    blocks = []
    for name in ("ajuste", "margen"):
        seq = development(name)
        ev = assess(seq)
        t, ok, r = ev["memory"], ev["okR"], ev["rankR"]
        bad = danger(seq[-1], t)
        top = float(r[ok & bad].max(initial=0.0))
        blocks.append(
            dict(group=name, danger=top, correct=int((ok & ~bad & (r > top)).sum()))
        )
    cfg = dict(
        calibracion=blocks, corte=max(0.70, max(k["danger"] for k in blocks) + 0.015)
    )
    (HERE / "AjusteR562.json").write_text(json.dumps(cfg, indent=2) + "\n")
    print(cfg)


def test(seq):
    cfg = json.loads((HERE / "AjusteR562.json").read_text())
    r = assess(seq)
    predicted = r["okR"] & (r["rankR"] > cfg["corte"])
    r["predR"] = np.where(predicted, r["memory"], np.nan)
    return r


if __name__ == "__main__":
    fit()
