"""Calibrar corrección y abstención por campaña, con prueba de regresión en controles."""

import numpy as np
from datos192 import W, ROOT, DEV, write
from ajustar190 import load as older
from fusion196 import inputs, fit_clock, time, riskfit, risks, accept
from reloj178 import counts


def load():
    a, t, g, z, err = older()
    from datos180 import profiles, tracked

    phy = []
    pred = []
    for k in DEV:
        keys = [r["key"] for r in tracked(profiles(k)[0])]
        with np.load(W / f"curvas{k}.npz") as f, np.load(W / f"pred{k}.npz") as p:
            assert f["keys"].tolist() == keys == p["keys"].tolist()
            phy.append(f["phy"])
            pred.append(p["z"])
    return a, t, g, z, err, np.concatenate(phy), np.concatenate(pred)


def utility(s):
    return (
        s["hit"]
        - 3 * (s["valid"] - s["hit"])
        - 9 * s["large"]
        - (s["mae"] or 0) * s["valid"]
    )


def fit(d, t, g):
    allrows = np.ones(len(t), bool)
    keep = d["keep"]
    out = dict(
        base=counts(t, keep, d["base"]), previous=counts(t, d["prior"], d["old"])
    )
    options = []
    for reg in (0, 50, 200, 800, 3200, 12800):
        val = np.zeros(len(t))
        for k in DEV:
            sel = g != k
            val[~sel] = time(d, fit_clock(d, t, sel, reg))[~sel]
        score = counts(t, keep, val)
        options.append((utility(score), reg, val, score))
    _, reg, date, _ = max(options, key=lambda v: v[0])
    out["clocks"] = [dict(reg=r, **s) for _, r, _, s in options]
    out["reg"] = reg
    policy = {"clock": fit_clock(d, t, allrows, reg)}
    final = time(d, policy["clock"])
    policy["risk"] = riskfit(d, t, allrows, final)
    full = risks(d, policy["risk"])
    cv = np.zeros_like(full)
    for k in DEV:
        sel = g != k
        train = time(d, fit_clock(d, t, sel, reg))
        cv[~sel] = risks(d, riskfit(d, t, sel, train))[~sel]
    candidates = []
    for guard in (0.005, 0.015, 0.05, 0.10):
        for acc in (0.35, 0.9, 1.45, 2.0):
            for large in (1.8, 2.6, 3.4):
                cut = [3.25, acc, large, guard, -1.0e6]
                # Holgura adicional más allá del control de mayor riesgo permitido.
                for s in (cv, full):
                    controls = (~np.isfinite(t)) & accept(d, s, [-1e6, *cut[1:]])
                    cut[0] = max(cut[0], float(s[controls, 0].max(initial=0)) + 0.6)
                for veto in (-1.0e6, 1.0, 1.6, 2.2):
                    rule = [*cut[:4], veto]
                    x = accept(d, cv, rule)
                    y = accept(d, full, rule)
                    c = counts(t, x, date)
                    r = counts(t, y, final)
                    assert c["fp"] == r["fp"] == 0
                    # Minimizar la diferencia entre predicciones fuera de campaña y reajuste.
                    score = min(utility(c), utility(r))
                    if c["valid"] < keep.sum() or r["valid"] < keep.sum():
                        continue
                    candidates.append(dict(cut=rule, cv=c, refit=r, utility=score))
    # Exigir como mínimo la cobertura anterior si alguna regla sin falsos la conserva.
    feasible = [
        v
        for v in candidates
        if min(v["cv"]["valid"], v["refit"]["valid"]) >= out["previous"]["valid"]
    ]
    best = max(feasible or candidates, key=lambda v: v["utility"])
    policy["cut"] = best["cut"]
    chosen = accept(d, cv, best["cut"])
    out.update(
        selected=best,
        options=len(candidates),
        new=counts(t, chosen & ~keep, date),
        lost=counts(t, keep & ~chosen, date),
        perGroup={k: counts(t, chosen & (g == k), date) for k in DEV},
    )
    return policy, out


def run():
    a, t, g, z, err, phy, pred = load()
    report = {}
    policies = {}
    for mode in ("full", "noShape", "noTrust"):
        d = inputs(a, z, err, phy, pred, mode)
        policies[mode], report[mode] = fit(d, t, g)
        print(mode, report[mode]["reg"], report[mode]["selected"], flush=True)
    write(ROOT / "Politica.json", policies)
    write(ROOT / "Desarrollo.json", report)


if __name__ == "__main__":
    run()
