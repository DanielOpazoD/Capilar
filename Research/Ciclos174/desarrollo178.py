"""Solo desarrollo. Elegir corrección robusta dejando fuera cada campaña completa."""

import numpy as np
from datos174 import ROOT, W, read, write, profiles, tracked, labels
from inferencia174 import load
from decision177 import calibrate, clock, quality_fit, fit_wait, combine, action
from reloj178 import design, clocks, stack, ridge_fit, decide, counts

DEV = [149, 155, 161, 167]


def prepare(k):
    rows, x = profiles(k)
    rr = tracked(rows)
    y, t = labels(rr)
    return x, rr, load(k), y, t


def fit():
    x, rr, d, y, t = prepare(149)
    policy = dict(cal=calibrate(d["n"], d["f"], y), prior=clock(y).tolist())
    policy["quality"] = quality_fit(x, y, policy["prior"]).tolist()
    a = []
    truth = []
    seeds = set()
    for k in DEV:
        x, rr, d, y, t = prepare(k)
        ids = {r["seed"] for r in rr}
        assert not seeds & ids
        seeds.update(ids)
        if k == 161:
            diff = np.array([r["start"] - r["onset"] for r in rr])
            policy["wait"] = fit_wait(action(combine(d, policy["cal"])), t, t + diff)
        a.append(design(*clocks(rr), d, policy["cal"]))
        truth.append(t)
    combined = stack(a)
    ref = np.concatenate(truth)
    comparison = []
    for penalty in (50, 150, 350, 750, 1600):
        blocks = []
        for j in range(len(a)):
            other = [i for i in range(len(a)) if i != j]
            model = ridge_fit(
                stack([a[i] for i in other]),
                np.concatenate([truth[i] for i in other]),
                penalty,
            )
            choice, date, reason = decide(a[j], model)
            blocks.append((choice, date))
        valid, dates = map(np.concatenate, zip(*blocks))
        report = counts(ref, valid, dates)
        utility = report["hit"] - report["valid"] * report["mae"] - 3 * report["large"]
        comparison.append(dict(penalty=penalty, score=utility, **report))
    best = max(comparison, key=lambda r: r["score"])["penalty"]
    policy["clock"] = ridge_fit(combined, ref, best)
    selected = next(r for r in comparison if r["penalty"] == best)
    report = dict(timing=comparison, bank={}, selected=selected)
    for k, z, t in zip(DEV, a, truth):
        valid, date, details = decide(z, policy["clock"])
        report["bank"][k] = dict(
            base=counts(t, z["prior"] | z["strict"], z["baseline"]),
            selected=counts(t, valid, date),
            extension=counts(t, valid & details["extension"], date),
        )
    print(policy["cal"]["alpha"], policy["cal"]["power"], comparison)
    print(report["bank"])
    assert not selected["fp"], "Los controles históricos bloquean el candidato"
    write(ROOT / "Desarrollo.json", report)
    write(ROOT / "Politica.json", policy)


if __name__ == "__main__":
    fit()
