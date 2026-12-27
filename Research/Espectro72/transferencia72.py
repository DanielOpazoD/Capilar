"""Comprobación exploratoria de transferencia. Nunca lee las cohortes ni los exámenes históricos."""

import numpy as np
from capas66 import save
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from banco72 import HERE
from lotes72 import DEV, table
from politica72 import clock
from senales72 import describe


def representation(a):
    views = ("rb", "green", "rgb")
    strength = np.array([a[k] for k in views])
    return [
        *strength,
        min(strength),
        np.ptp(strength),
        max(a[k + "Sup"] for k in views),
        max(a[k + "D"] for k in views),
        min(a[k + "Weak"] for k in views),
        a["width"],
        a["delay"],
        a["spread"],
        a["gap"],
        a["z"],
        a["old"],
        a["raw"],
        a["risk"],
        a["change"],
        a["noise"],
        np.log1p(a["snr"]),
        abs(a["blue"]),
        abs(a["mismatch"]),
        a["pulp"],
        a["shaft"],
        a["relative"],
        a["null"],
        a["stable"],
        a["clip"],
        a["delta"],
        a["initial"],
    ]


def rows():
    # Mantener cada perturbación y cada hermano con la mano original.
    source = {}
    for name in DEV:
        for r, e, p, h in table(name):
            if name != "estres":
                seed = r["seed"]
                assert source.setdefault(seed, name) == name
            else:
                seed = r["seed"]
                assert seed in source and r["T"] is None
            if not h:
                continue
            a = describe(p["reference"], p["signal"], p["trial"], h)
            t = clock(a)
            positive = r["T"] is not None
            issue = 5.7 <= t <= 9.1 and min(a[k] for k in ("rb", "green", "rgb")) > 0 and a["gap"] <= 0
            yield (
                source[seed],
                seed,
                representation(a),
                positive,
                abs(t - r["T"]) if positive else -1.0,
                issue,
                e is not None,
            )


def check():
    data = list(rows())
    group, seed, x, positive, error, screen, prior = map(np.asarray, zip(*data, strict=True))
    assert set(group) == set(DEV) - {"estres"}
    x = np.array(x, dtype=float)
    assert np.isfinite(x).all()

    def votes(training, query):
        assert not set(seed[training]) & set(seed[query])
        scaler = StandardScaler().fit(x[training])
        model = LogisticRegression(alpha=10.0, solver="lbfgs", max_iter=1000)
        model.fit(scaler.transform(x[training]), positive[training])
        return model.decision_function(scaler.transform(x[query]))

    report = {}
    for name in sorted(set(group)):
        test = group == name
        outer = votes(~test, test)
        inner = np.zeros(len(x))
        for other in sorted(set(group) - {name}):
            q = group == other
            inner[q] = votes(~(q | test), q)
        # Duplicar las probabilidades relativas máximas de un negativo en las predicciones internas.
        threshold = max(0.0, float(inner[~test & screen & ~positive].max())) + np.log(2)
        emit = screen[test] & ~prior[test] & (outer >= threshold)
        t = error[test][emit]
        report[str(name)] = dict(
            hands=len(np.unique(seed[test])),
            eligible=int(test.sum()),
            threshold=float(threshold),
            fp=int((t < 0).sum()),
            added=int((t >= 0).sum()),
            hit=int(((t >= 0) & (t < 0.5)).sum()),
            mae=float(t[t >= 0].mean()) if (t >= 0).any() else None,
        )
    summary = {
        k: sum(r[k] for r in report.values()) for k in ("hands", "eligible", "fp", "added", "hit")
    }
    summary["banksWithHit"] = sum(r["hit"] > 0 for r in report.values())
    summary["readyForIndependentStudy"] = summary["fp"] == 0 and summary["banksWithHit"] >= 4
    save(HERE / "Transferencia.json", dict(groups=report, summary=summary))
    print(summary)


if __name__ == "__main__":
    check()
