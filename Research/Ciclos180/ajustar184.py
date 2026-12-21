"""Desarrollo por campaña. No leer el examen 185 ni la prueba pareada."""

from datos180 import ROOT, W, DEV, prepare, write, subset
from evidencia182 import fit
from lectura184 import branches, expansion
from reloj180 import solve, predict
from reloj178 import counts
from inferir183 import add
import numpy as np


def holdout(a, t, group, mode, reg):
    z = a["take"]
    pred = np.zeros_like(t)
    for j in DEV:
        test = group == j
        model = solve(a, t, z & ~test, mode, reg)
        pred[test] = predict(subset(a, test), model)[0]
    return pred


def crossfit(a, t, group, pred):
    b = {}
    for k in DEV:
        test = group == k
        model = fit(a, t, ~test, pred)
        for name, v in branches(subset(a, test), model).items():
            b.setdefault(name, np.zeros(len(t), dtype=v.dtype))[test] = v
    return b


def timing(a, t, group, mode):
    # Mayor peso a los errores de un segundo o más. La regla no aprende de las admisiones nuevas.
    trials = []
    for reg in [0.002, 0.01, 0.05, 0.25]:
        date = holdout(a, t, group, mode, reg)
        m = counts(t, a["take"], date)
        utility = m["hit"] - m["mae"] * m["valid"] - 3 * m["large"]
        trials.append(dict(reg=reg, utility=utility, **m))
    best = max(trials, key=lambda v: v["utility"])
    return (
        solve(a, t, a["take"], mode, best["reg"]),
        trials,
        holdout(a, t, group, mode, best["reg"]),
    )


def run():
    a, t, k, rows = prepare()
    add(a, np.concatenate([np.load(W / f"gpu{j}.npy") for j in DEV]))
    z = a["take"]
    policy = {}
    report = {}
    for mode, name in [(180, "clock180"), (181, "clock181"), (183, "clock")]:
        policy[name], report[name], date = timing(a, t, k, mode)
    b = crossfit(a, t, k, date)
    policy["evidence"] = fit(a, t, np.ones(len(t), bool), date)
    fitted = branches(a, policy["evidence"])
    base = z | b["rescue"]
    report["reference"] = counts(t, z, a["t178"])
    report["optical"] = counts(t, b["rescue"], date)
    assert not report["optical"]["fp"]
    candidates = []
    for accuracy in [0.7, 1.0, 1.3, 1.6]:
        for tail in [2.0, 2.75, 3.5]:
            border = 2.8
            for stats in [b, fitted]:
                active = (
                    (~np.isfinite(t))
                    & stats["high"]
                    & (stats["acc"] > accuracy)
                    & (stats["tail"] > tail)
                )
                border = max(
                    border, float(stats["cross"][active].max(initial=0.0)) + 0.35
                )
            cut = dict(accuracy=accuracy, tail=tail, cross=border)
            extra = expansion(b, cut) & ~base
            s = counts(t, extra, date)
            r = counts(t, expansion(fitted, cut) & ~base, date)
            assert s["fp"] == r["fp"] == 0
            # Penalizar errores medianos y grandes por encima del valor de un acierto.
            score = s["hit"] - 2 * (s["valid"] - s["hit"]) - 6 * s["large"]
            candidates.append(dict(cut=cut, crossfit=s, refit=r, score=score))
    best = max(candidates, key=lambda v: v["score"])
    policy["cut"] = (
        best["cut"] if best["score"] > 0 else dict(cross=1e6, accuracy=1e6, tail=1e6)
    )
    final = base | expansion(b, policy["cut"])
    report.update(
        alternatives=candidates,
        selected=policy["cut"],
        crossfit=counts(t, final, date),
        sets={j: counts(t, final & (k == j), date) for j in DEV},
    )
    write(ROOT / "Desarrollo.json", report)
    write(ROOT / "Politica.json", policy)
    print(report["reference"], report["optical"], best, report["crossfit"])


if __name__ == "__main__":
    run()
