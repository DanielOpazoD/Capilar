"""Selección en campañas de desarrollo, excluidas de una en una."""

import numpy as np
from rutas204 import DEV, U as V, A, ROOT, write
from ajustar202 import matrix as earlier
from incertidumbre204 import truth, calibrate
from reloj178 import counts
from ajustar196 import load
from fusion202 import clockfit, clock, riskfit, risk
from fusion208 import inputs, candidate, approve


def matrix(name):
    out = []
    for k in DEV:
        with np.load(V / f"{name}{k}.npz") as f, np.load(A / f"celdas{k}.npz") as base:
            assert f["keys"].tolist() == base["keys"].tolist()
            out.append(f["z"])
    return np.concatenate(out)


def utility(c):
    return (
        c["hit"]
        - 4 * (c["valid"] - c["hit"])
        - 12 * c["large"]
        - (c["mae"] or 0) * c["valid"]
    )


def select(d, t, g):
    allrows = np.ones(len(t), bool)
    baseline = counts(t, d["accepted"], d["previous"])
    assert not baseline["fp"]
    options = []
    fold = np.zeros(len(t))
    for reg in [0, 60, 200, 700, 2500, 8500]:
        for k in DEV:
            i = g != k
            fold[~i] = clock(d, clockfit(d, t, i, reg))[~i]
        options.append(dict(reg=reg, **counts(t, d["accepted"] | d["eligible"], fold)))
    best = max(options, key=utility)
    reg = best["reg"]
    model = clockfit(d, t, allrows, reg)
    point = clock(d, model)
    policy = riskfit(d, t, allrows, point)
    full = risk(d, policy)
    cv = np.zeros_like(full)
    for k in DEV:
        i = g != k
        date = clock(d, clockfit(d, t, i, reg))
        fold[~i] = date[~i]
        cv[~i] = risk(d, riskfit(d, t, i, date))[~i]
    # Si un control se acerca a la región de admisión, se eleva el mínimo.
    ranking = []
    negative = ~np.isfinite(t)
    for hit in [0.25, 0.8, 1.3, 1.8]:
        for safe in [1.8, 2.5, 3.2]:
            for guard in [0.01, 0.03, 0.07, 0.12]:
                for near in [0.015, 0.05, 0.15]:
                    rule = dict(hit=hit, safe=safe, guard=guard, near=near)
                    bound = max(
                        float(s[negative & candidate(d, s, rule), 0].max(initial=0))
                        for s in [cv, full]
                    )
                    for veto in [-1e6, 1.5, 2.3, 3.0]:
                        check = dict(rule, veto=veto, cross=max(3.8, bound + 0.85))
                        c = counts(t, approve(d, cv, check), fold)
                        f = counts(t, approve(d, full, check), point)
                        if (
                            c["fp"]
                            or f["fp"]
                            or min(c["valid"], f["valid"]) < baseline["valid"] * 0.90
                        ):
                            continue
                        ranking.append(
                            dict(
                                rule=check,
                                cv=c,
                                refit=f,
                                utility=min(utility(c), utility(f)),
                            )
                        )
    chosen = max(ranking, key=lambda v: v["utility"])
    chosen_cv = approve(d, cv, chosen["rule"])
    report = dict(
        baseline=baseline,
        options=options,
        reg=reg,
        chosen=chosen,
        recovered=counts(t, chosen_cv & ~d["accepted"], fold),
        lost=counts(t, d["accepted"] & ~chosen_cv, fold),
        groups={k: counts(t, chosen_cv & (g == k), fold) for k in DEV},
        feasible=len(ranking),
    )
    return dict(clock=model, risk=policy, rule=chosen["rule"]), report


if __name__ == "__main__":
    import sys

    test = "--ensayo" in sys.argv
    a, t, g, z, err, _, old = load()
    net = earlier("pred")
    if test:
        mid = 0.32 * (1 - net[:, :, :38].cumsum(2))
        proxy = np.stack([mid - 0.03, mid, mid + 0.03], 3).reshape(len(t), 4, 114)
        new = np.concatenate([net, net[:, :, 38:39], proxy], 2)
    else:
        new = matrix("pred")
    d = inputs(a, z, err, old, net, earlier("hz"), new, matrix("spatial"))
    policy, report = select(d, t, g)
    seeds, target = truth(167)
    policy["optical"] = calibrate(new[g == 167], target, seeds)
    report["optical"] = policy["optical"]
    print(report, flush=True)
    if not test:
        write(ROOT / "Politica.json", policy)
        write(ROOT / "Desarrollo.json", report)
