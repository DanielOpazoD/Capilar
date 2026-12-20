"""Prueba de atajos en datos históricos. No habilita lecturas tempranas."""

from modelo77 import TRAIN, CAL
from rasgos77 import records, aligned, optical, HOME, HERE
import json
import numpy as np
from sklearn.ensemble import (
    HistGradientBoostingClassifier as Clf,
    HistGradientBoostingRegressor as Reg,
)
from sklearn.metrics import roc_auc_score


def bank(groups):
    y = []
    features = []
    for g in groups:
        rows = aligned(records(g))
        x = np.load(HOME / "datos" / (g + ".npy"), mmap_mode="r")
        keep = [i for i, r in enumerate(rows) if r["name"] not in ("temprana", "reto")]
        for i in keep:
            r = rows[i]
            y.append([r["T"] or -1, r["case"] == "parada"])
        for part in range(0, len(keep), 200):
            z = x[keep[part : part + 200]].astype("f")
            a = [z[:, 0, :, 12:15].mean(1)]
            for end in (5, 15, 23, 31, 38):
                a.append(optical(z[:, :end]))
            features.append(np.column_stack(a))
    return np.vstack(features), np.array(y)


def compare():
    train, y = bank(TRAIN)
    test, u = bank(CAL)
    result = []
    opts = dict(
        max_iter=65,
        max_leaf_nodes=9,
        min_samples_leaf=30,
        l2_regularization=2,
        early_stopping=False,
        random_state=77,
    )
    for i, t in enumerate([0, 1.5, 4, 6, 8, 9.75]):
        x = train[:, : 3 + 45 * i]
        z = test[:, : 3 + 45 * i]
        assert i < 5 or x.shape == train.shape
        a = (y[:, 0] > 0) | (y[:, 1] == 1)
        b = (u[:, 0] > 0) | (u[:, 1] == 1)
        prob = Clf(**opts).fit(x[a], y[a, 0] > 0).predict_proba(z[b])[:, 1]
        assert np.isfinite(x).all() and np.isfinite(z).all()
        ok = u[b, 0] > 0
        pos = u[:, 0] > 0
        estimate = Reg(**opts).fit(x[y[:, 0] > 0], y[y[:, 0] > 0, 0]).predict(z[pos])
        err = estimate - u[pos, 0]
        stats = dict(
            end=t,
            n=int(sum(ok)),
            stalls=int(sum(~ok)),
            auc=roc_auc_score(ok, prob),
            mae=float(abs(err).mean()),
            bias8=float(err[u[pos, 0] >= 8].mean()),
            hit=int(sum(abs(err) < 0.5)),
        )
        result.append(stats)
        print(stats, flush=True)
    (HERE / "Prefijos.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    compare()
