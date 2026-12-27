"""Relojes auxiliares con capacidad equivalente para aislar el efecto del área."""

import json
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor
from extraer545 import WORK
from gradiente545 import NAMES

COLUMN = dict(centro=5, C25=0, A25=1, C81=2, A169=3, huella=4, gradiente=4, permutada=4)


class Signals:
    def __init__(self, path):
        with np.load(path) as z:
            self.m = json.loads(str(z["meta"]))
            self.d = {k: z[k] for k in NAMES}
            self.valid = z["valid"].astype(bool)
            self.anatomy = z["spatial"].astype(bool)
            self.end, self.flow = z["quality"].T
            self.delta = z["delta"]
            self.area = {k[5:]: z[k] for k in z if k.startswith("area_")}
        self.y = np.array([r["T"] or 0.0 for r in self.m])
        self.post = np.array([r["post"] for r in self.m])
        self.hit = (self.y > 0) & (self.y <= self.post)
        self.safe = np.array(
            [
                r["onset"] >= 0.55
                and r["quality"] >= 4
                and not r["veto"]
                and r["confidence"] >= 0.9
                and r["second"] <= 0.05
                for r in self.m
            ]
        )
        for i in range(0, len(self.m), 9):
            part = self.m[i : i + 9]
            assert len(set(v["seed"] for v in part)) == 1
            assert [(v["case"], v["crf"]) for v in part] == [
                (a, b) for a in ("llega", "detenida", "nula") for b in (0, 18, 28)
            ]
        self.good = self.valid.all(1)
        self.ids = set(r["seed"] for r in self.m)
        assert len(self.ids) * 9 == len(self.m)


def estimators(train, key):
    params = dict(
        n_estimators=192,
        max_depth=10,
        min_samples_leaf=5,
        max_features=0.65,
        random_state=545,
        n_jobs=4,
    )
    x = train.d[key]
    # Mismas filas para todos los competidores, incluidas las paradas y los controles.
    usable = train.good
    y = train.hit
    cls = ExtraTreesClassifier(**params).fit(x[usable], y[usable])
    reg = ExtraTreesRegressor(**params).fit(x[usable & y], train.y[usable & y])
    return cls, reg


def predict(models, data, key):
    clf, reg = models
    clf.n_jobs = reg.n_jobs = 1
    a = data.d[key]
    y = reg.predict(a)
    score = clf.predict_proba(a)[:, 1]
    valid = data.valid[:, NAMES.index(key)]
    gate = (
        valid
        & data.safe
        & (data.flow > 0.40)
        & (y < data.end - 0.20)
        & (data.end <= 2.65)
    )
    return score, y, gate


def calibrate(models, dev, key):
    s, t, ok = predict(models, dev, key)
    bad = ~dev.hit | ~dev.anatomy[:, COLUMN[key]] | (abs(t - dev.y) >= 0.50)
    return max(0.60, float(s[bad & ok].max(initial=0))) + 0.015


def train(folder=WORK):
    fit, cal = [Signals(folder / (k + ".npz")) for k in ["fit", "cal"]]
    assert fit.ids.isdisjoint(cal.ids)
    models = {}
    for k in NAMES:
        model = estimators(fit, k)
        models[k] = (model, calibrate(model, cal, k))
    return models


if __name__ == "__main__":
    import joblib

    all_models = train()
    joblib.dump(all_models, WORK / "models.local", compress=2)
    (WORK / "cuts.json").write_text(
        json.dumps({k: v[1] for k, v in all_models.items()}, indent=2) + "\n"
    )
    print("OK", len(all_models))
