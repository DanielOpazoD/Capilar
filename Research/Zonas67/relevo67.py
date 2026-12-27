"""Aprender cuándo recuperar una abstención. La señal, la selección y la evaluación tienen entradas distintas."""

import json
import sys

import numpy as np

from banco67 import HERE, ROOT, save, sha
from evidencias67 import features
from inferir67 import fingerprint, ids_for, recover
from trayectoria67 import clock

DEV = "ajuste"
POLICY = HERE / "Politica.json"


def read(p):
    return json.loads(p.read_text())


def extract(name, mode="anclado", shift=0.0):
    rows = read(ROOT / f"{name}.json")
    n = len(rows) // len(ids_for(name))
    items = []
    if mode == "anclado":
        tracking = read(ROOT / "anclas" / f"{name}.json")
        assert tracking["registro"] == sha(HERE / "registro67.py") and tracking["net"] == fingerprint()
    for i, (seed, z, q, _) in enumerate(recover(name)):
        positions = (
            np.load(ROOT / "anclas" / f"{seed}.npy", allow_pickle=False)
            if mode == "anclado"
            else [None] * n
        )
        with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as d:
            x = d["rgb"]
        for j in range(n):
            r = rows[i * n + j]
            assert r["seed"] == seed
            stamp = clock(len(x[j]), r["fps"])
            item = features(x[j], z[j], q[j], stamp, mode, positions[j], shift)
            items.append(dict(key=r["key"], observation=item))
    return items


def source(name, mode="anclado"):
    prefix = ROOT / f"{name}-{mode}.json"
    sig = {
        **fingerprint(),
        **{
            n: sha(HERE / n)
            for n in (
                "reposo67.py",
                "registro67.py",
                "trayectoria67.py",
                "evidencias67.py",
                "relevo67.py",
            )
        },
    }
    if not prefix.exists() or read(prefix)["sources"] != sig:
        save(prefix, dict(sources=sig, values=extract(name, mode)))
    return read(prefix)["values"]


def matrix(items, names):
    return np.asarray(
        [
            [r["observation"]["signals"][k] for k in names] if r["observation"] else [0.0] * len(names)
            for r in items
        ]
    )


def grow():
    # Usar solo las manos reservadas a este ajuste. No guardar pickle ni objetos ejecutables.
    from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor
    from sklearn.linear_model import Ridge

    rows = read(ROOT / "puente.json")
    items = source("puente")
    assert [r["key"] for r in rows] == [v["key"] for v in items]
    valid = np.array([v["observation"] is not None for v in items])
    labels = np.array([r["T"] or -1.0 for r in rows])
    names = sorted(next(r["observation"]["signals"] for r in items if r["observation"]))
    x = matrix(items, names)
    positive = valid & (labels > 0)
    # Para distinguir cruce alcanzado usamos también cruces rápidos. No enseñar a clasificar por duración.
    crossed = np.array(
        [
            r["T"] is not None
            and v["observation"] is not None
            and r["T"] + r["start"] <= v["observation"]["at"]
            for r, v in zip(rows, items)
        ]
    )
    assert positive.sum() > 90
    trees = {}
    configs = [
        (
            "cruce",
            ExtraTreesClassifier(
                n_estimators=260,
                min_samples_leaf=3,
                max_features=0.27,
                max_depth=13,
                random_state=67015,
                n_jobs=4,
            ),
            valid,
            crossed,
        ),
        (
            "tiempo",
            ExtraTreesRegressor(
                n_estimators=180,
                min_samples_leaf=3,
                max_features=0.40,
                max_depth=12,
                random_state=67016,
                n_jobs=4,
            ),
            positive,
            labels,
        ),
    ]
    for k, model, sel, y in configs:
        model.fit(x[sel], y[sel])
        data = [t.tree_ for t in model.estimators_]
        size = max(t.node_count for t in data)
        for field in ("children_left", "children_right", "feature", "threshold", "value"):
            a = np.zeros(
                (len(data), size), dtype=np.float64 if field in ("value", "threshold") else "i"
            )
            for j, node in enumerate(data):
                v = getattr(node, field)
                if field == "value":
                    v = v[:, 0, :]
                    v = v[:, 1] / v.sum(1) if k == "cruce" else v[:, 0]
                a[j, : len(v)] = v
            trees[k + "_" + field] = a
        target = model.predict_proba(x)[:, 1] if k == "cruce" else model.predict(x)
        np.testing.assert_allclose(tree(trees, k, x), target, atol=1.0e-7)
    # Un ajuste lineal independiente evita que el promedio de árboles recorte los extremos.
    loc = x[positive].mean(0)
    scale = x[positive].std(0).clip(0.002)
    ridge = Ridge(alpha=400.0).fit((x[positive] - loc) / scale, labels[positive])
    trees.update(mean=loc, scale=scale, coef=ridge.coef_, bias=ridge.intercept_, names=np.array(names))
    np.savez_compressed(HERE / "pesos" / "lector.npz", **trees)
    print("Puente", len(rows), int(positive.sum()), int(valid.sum()), len(names), flush=True)


def tree(data, k, x):
    left, right, feature, thr, val = [
        data[k + "_" + f] for f in ("children_left", "children_right", "feature", "threshold", "value")
    ]
    i = np.arange(len(left))[None]
    j = np.zeros((len(x), len(left)), dtype=int)
    rows = np.arange(len(x))[:, None]
    x = x.astype("f")
    for _ in range(16):
        child = left[i, j]
        if (child < 0).all():
            break
        j = np.where(child < 0, j, np.where(x[rows, feature[i, j]] <= thr[i, j], child, right[i, j]))
    assert (left[i, j] < 0).all()
    return val[i, j].mean(1)


def reader():
    with np.load(HERE / "pesos/lector.npz", allow_pickle=False) as f:
        return dict(f)


def proposals(items, data):
    x = matrix(items, data["names"])
    p = tree(data, "cruce", x)
    reg = tree(data, "tiempo", x)
    ridge = (x - data["mean"]) / data["scale"] @ data["coef"] + data["bias"]
    output = []
    for v, prob, r, linear in zip(items, p, reg, ridge):
        o = v["observation"]
        if o is None:
            output.append(None)
            continue
        f = o["diagnostic"]
        t = float(0.42 * r + 0.28 * linear + 0.30 * f["est"])
        mix = float(0.5 * prob + 0.32 * f["avgprob"] + 0.18 * f["localprob"])
        stability = np.exp(-0.75 * f["spread"] - 0.24 * abs(linear - r) - 0.13 * f["instability"])
        scores = dict(
            arbol=float(prob),
            consenso=mix,
            continuidad=float(0.6 * prob + 0.4 * f["minprob"]),
            soporte=float(0.74 * mix + 0.26 * stability),
            temporal=f["avgprob"],
        )
        # Ninguna observación posterior a la primera ventana de confirmación interviene.
        c = o["rest"]
        consistent = (
            c is not None
            and c["amp0"] >= 5.0
            and -0.07 < c["end0"] < 0.10
            and -0.07 < c["end1"] < 0.10
            and c["change1"] > 0.045
            and c["middle1"] > 0.25
            and c["before1"] - c["end1"] > 0.020
        )
        ready = (
            consistent
            and 5.70 <= t <= 8.85
            and f["spread"] < 1.0
            and f["latevis"] > 0.88
            and f["jitter"] < 2.5
            and f["vmin"] > 0.65
            and f["peak"] > 0.022
            and f["minprob"] > 0.30
            and f["remain"] < 0.14
        )
        output.append(
            dict(
                start=o["start"],
                at=o["at"],
                stop=o["stop"],
                t=t,
                tree=float(r),
                linear=float(linear),
                net=f["est"],
                scores=scores,
                ready=bool(ready),
            )
        )
    return output


def apply(event, p, rule):
    if event is not None:
        return event
    if p is None or not p["ready"] or p["scores"][rule["method"]] <= rule["above"]:
        return None
    return dict(onset=p["start"], at=p["at"], t90=p["t"])


def manifest():
    return {
        **fingerprint(),
        **{
            n: sha(HERE / n)
            for n in (
                "Plan.md",
                "registro67.py",
                "reposo67.py",
                "Adenda.md",
                "banco67.py",
                "red67.py",
                "entrenar67.py",
                "puente67.py",
                "trayectoria67.py",
                "evidencias67.py",
                "relevo67.py",
                "referencia67.py",
                "pesos/lector.npz",
            )
        },
    }


def calibrate():
    from evaluar61 import score

    a = read(ROOT / "ajuste.json")
    ref = read(ROOT / "ajuste-base.json")
    featureset = source(DEV)
    assert [r["key"] for r in a] == [x["key"] for x in ref] == [x["key"] for x in featureset]
    results = proposals(featureset, reader())
    trials = []
    for r, e, p in zip(a, ref, results, strict=True):
        if e["event"] or not p or not p["ready"]:
            continue
        check = score(r, {"at": p["at"], "t90": p["t"]})
        trials.append((r, p, check))
    options = []
    for method in ("consenso", "continuidad", "arbol", "soporte", "temporal"):
        bad = [p["scores"][method] for r, p, z in trials if z["fp"]]
        limit = max(0.65, max(bad, default=0.0))
        # Margen adicional de seguridad, antes de mirar las otras dos cámaras.
        limit += 0.10 * (1.0 - limit)
        new = [(r, z) for r, p, z in trials if p["scores"][method] > limit]
        assert not any(z["fp"] for r, z in new)
        hits = sum(z["hit"] for r, z in new)
        nslow = sum(r["case"] == "lento" and z["hit"] for r, z in new)
        options.append(
            dict(
                method=method,
                above=float(limit),
                falseTrials=len(bad),
                added=len(new),
                hits=hits,
                slow=nslow,
                mae=float(np.mean([z["error"] for r, z in new])) if new else None,
            )
        )
    selected = max(
        options,
        key=lambda v: (
            2 * v["slow"] + v["hits"] - 2 * (v["added"] - v["hits"]),
            v["hits"],
            -(v["mae"] or 100),
        ),
    )
    if not selected["added"]:
        selected = options[0]
    out = dict(
        sources=manifest(),
        names=["puente", "ajuste"],
        trials=len(trials),
        candidates=options,
        rule=selected,
    )
    print(json.dumps(out["candidates"]), selected, flush=True)
    if POLICY.exists():
        assert read(POLICY) == out
    else:
        save(POLICY, out)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        if k == "puente":
            grow()
        elif k == "fijar":
            calibrate()
        elif k == "ajuste":
            source(DEV)
        else:
            raise ValueError(k)
