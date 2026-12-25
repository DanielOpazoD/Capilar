"""Una vía adicional de investigación. Nunca sobrescribir el reloj experimental de 544."""

import json
from functools import lru_cache

import numpy as np

from campos552 import HERE


def design(ev, base, short):
    # Los canales de 544 y 550 solo existen en la ventana corta.
    t = ev["net"].copy()
    f = ev["features"]
    if short:
        legacy = np.nan_to_num(base[:, 1:], nan=0.0)
        usable = (
            (base[:, 3] > 0.30)
            & (abs(base[:, 3] - t) < 0.42)
            & (abs(base[:, 13] - t) < 0.42)
        )
        t = np.where(usable, 0.55 * t + 0.225 * (base[:, 3] + base[:, 13]), t)
        f = np.column_stack([f, legacy])
    else:
        # No extrapolar el voto de un motor especializado en vídeos de dos segundos.
        p = ev["posterior"]
        agree = (abs(t - p) < 0.60) & ev["robust"]
        t = np.where(agree, 0.85 * t + 0.15 * p, t)
    # El seguimiento y la evidencia de blanqueamiento se imponen antes de cualquier rescate.
    eligible = (
        ev["ok"]
        & (ev["sustained"] > 0.24)
        & (ev["hit"] > 0.45)
        & (ev["spread"] < 0.10 + 0.13 * t)
    )
    eligible &= (
        (ev["shift"] < 0.20 + 0.075 * t)
        & (t < ev["end"] - 0.09)
        & (t <= 8)
        & (t > 0.32)
    )
    eligible &= (
        (ev["agree"] > 0.10) | (ev["bend"] > 0.10) | (abs(ev["residual"]) < 0.16)
    )
    return f.astype("f"), t, eligible


def score(ev, prob):
    # Combinación predefinida. La salida de la red es un índice, no un riesgo clínico.
    return (
        0.54 * prob + 0.30 * ev["hit"] + 0.12 * ev["sustained"] + 0.04 * ev["progress"]
    )


def export(forest):
    offsets = []
    left = []
    right = []
    feature = []
    threshold = []
    value = []
    i = 0
    for tree in forest.estimators_:
        v = tree.tree_
        offsets.append(i)
        left.extend(np.where(v.children_left < 0, -1, v.children_left + i))
        right.extend(np.where(v.children_right < 0, -1, v.children_right + i))
        feature.extend(np.maximum(v.feature, 0))
        threshold.extend(v.threshold)
        value.extend(v.value[:, 0, 1] / v.value[:, 0].sum(1))
        i += v.node_count
    return dict(
        start=offsets,
        left=left,
        right=right,
        column=feature,
        split=threshold,
        value=value,
    )


def route(x, forest):
    col, split, value = [np.asarray(forest[k]) for k in ["column", "split", "value"]]
    left, right = [np.asarray(forest[k]) for k in ["left", "right"]]
    cur = np.broadcast_to(forest["start"], (len(x), len(forest["start"])))
    for _ in range(14):
        a = left[cur]
        if (a < 0).all():
            break
        low = x[np.arange(len(x))[:, None], col[cur]] <= split[cur]
        cur = np.where(a < 0, cur, np.where(low, a, right[cur]))
    assert (left[cur] < 0).all()
    return value[cur].mean(1)


def join(parts):
    return {key: np.concatenate([p[key] for p in parts]) for key in parts[0]}


def calibrate(data, ev, target, name):
    from sklearn.ensemble import ExtraTreesClassifier

    short = name == "corto"
    x, t, usable = design(ev, data["base"], short)
    bad = ~target["visible"] | ~target["anatomy"] | (abs(t - target["y"]) >= 0.5)
    # Separar manos completas en cada bloque de ocho. La selección no depende de sus respuestas.
    hands = data["hands"]
    fold = (hands - 1) // 4 % 2 == 0
    assert not set(hands[fold]).intersection(hands[~fold])
    # Excluir del aprendizaje de la confianza las muestras sin blanqueamiento y sin soporte.
    keep = fold & ~(target["case"] == "nula")
    forest = ExtraTreesClassifier(
        n_estimators=192,
        max_depth=9,
        min_samples_leaf=4,
        max_features=0.48,
        class_weight="balanced",
        n_jobs=2,
        random_state=5565,
    )
    forest.fit(x[keep], (~bad)[keep])
    params = export(forest)
    prob = route(x, params)
    np.testing.assert_allclose(forest.predict_proba(x)[:, 1], prob, atol=1e-8)
    s = score(ev, prob)
    unsafe = bad & usable
    group_max = lambda k: float(s[unsafe & k].max(initial=0))
    # Veto sobre todas las manos de ajuste, incluida la mitad no usada para aprender la confianza.
    cut = max(0.70, group_max(~fold) + 0.02, group_max(fold) + 0.02)
    rescue = usable & (s > cut)
    assert not np.any(bad & rescue)
    if short:
        rescue &= ~np.isfinite(data["base"][:, 0])
    # Envolvente empírica al 90 % sobre los candidatos visibles, agrupados por mano.
    den = 0.09 + 0.04 * t + ev["spread"]
    common = (~fold) & target["visible"] & target["anatomy"] & ev["ok"]
    scaled = abs(t - target["y"]) / den
    errors = np.array(
        [np.max(scaled[common & (hands == s)]) for s in np.unique(hands[common])]
    )
    radius = (
        float(
            np.sort(errors)[
                min(len(errors) - 1, int(np.ceil(0.90 * (len(errors) + 1))) - 1)
            ]
        )
        if len(errors) >= 10
        else None
    )
    np.savez_compressed(HERE / f"Confianza-{name}.npz", **params)
    card = dict(
        ajuste=int(len(np.unique(hands[fold]))),
        umbral=int(len(np.unique(hands[~fold]))),
        observaciones=len(s),
        visibles=int(target["visible"].sum()),
        elegibles=int(usable.sum()),
        fueraEntrenamiento=group_max(~fold),
        peligro=group_max(fold),
        corte=cut,
        rescates=int(rescue.sum()),
        manosRescatadas=len(np.unique(hands[rescue])),
        radio=radius,
        manosRadio=len(errors),
    )
    print(name, card, flush=True)
    return card


@lru_cache(None)
def params(name):
    info = json.loads((HERE / "Ajuste556.json").read_text())[name]
    with np.load(HERE / f"Confianza-{name}.npz", allow_pickle=False) as f:
        return info, {k: f[k] for k in f.files}


def decide(ev, base, mode):
    short = mode == "corto"
    cfg, forest = params("corto" if short else "extendido")
    x, t, ok = design(ev, base, short)
    s = score(ev, route(x, forest))
    passed = ok & (s > cfg["corte"])
    old = base[:, 0] if short else np.full(len(t), np.nan)
    result = np.where(np.isfinite(old), old, np.where(passed, t, np.nan))
    rad = (cfg["radio"] if cfg["radio"] is not None else np.inf) * (
        0.09 + 0.04 * t + ev["spread"]
    )
    reason = np.select(
        [
            np.isfinite(old),
            passed & ev["equivalent"],
            passed & ev["robust"],
            passed,
            ~ev["ok"],
            ~ok,
        ],
        ["544", "meseta", "curvatura", "temporal", "soporte", "persistencia"],
        default="confianza",
    )
    return dict(
        pred=result,
        raw=t,
        passed=passed,
        eligible=ok,
        score=s,
        reason=reason,
        radius=rad,
    )
