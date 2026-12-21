"""Análisis descriptivo. No altera pesos, aceptación ni criterio de éxito."""

import json
from collections import Counter
import numpy as np
from comparar197 import ROOT, read, compare


def dates(rows):
    # Una fecha condicional por brazo y otra para la mezcla de probabilidades.
    x = np.array([r["predictions"] for r in rows])[:, :, :38]
    x = np.concatenate([x, x.mean(1, keepdims=True)], axis=1).clip(1e-10)
    x /= x.sum(2, keepdims=True)
    c = x.cumsum(2)
    j = (c < 0.5).sum(2)
    i, b = np.indices(j.shape)
    return 0.5 + 0.25 * j + 0.25 * (0.5 - c[i, b, j]) / x[i, b, j]


def factors(rows):
    group = [
        r
        for r in rows
        if r["bank"] == "estres" and r["T"] is not None and "predictions" in r
    ]
    t = np.array([r["T"] for r in group])
    errors = abs(dates(group) - t[:, None])
    narrow, wide, narrow_cost, wide_cost, combined = errors.T
    deltas = np.column_stack(
        [
            wide - narrow,
            wide_cost - narrow_cost,
            narrow_cost - narrow,
            wide_cost - wide,
            combined - narrow,
            (wide_cost - narrow_cost) - (wide - narrow),
        ]
    )
    people = np.array([r["seed"] for r in group])
    unique = np.unique(people)
    sums = np.array([deltas[people == p].sum(0) for p in unique])
    n = np.array([(people == p).sum() for p in unique])
    rng = np.random.default_rng(196)
    weights = rng.dirichlet(np.ones(len(unique)), 30000)
    draws = (weights @ sums) / (weights @ n)[:, None]
    names = [
        "range",
        "rangeWithCost",
        "costNarrow",
        "costWide",
        "ensembleVsNarrow",
        "interaction",
    ]
    return {
        k: dict(
            mean=float(deltas[:, i].mean()),
            interval=np.quantile(draws[:, i], [0.025, 0.975]).tolist(),
            improved=float((draws[:, i] < 0).mean()),
        )
        for i, k in enumerate(names)
    }


def component(rows, k):
    good = [r for r in rows if np.isfinite(compare(r, k)[0])]
    if not good:
        return dict(n=0)
    start = np.array([r[k]["onset"] - r["start"] for r in good])
    duration = np.array([r[k]["t90"] - r["T"] for r in good])
    end = start + duration
    wait = np.array([r[k]["at"] - r["start"] - r["T"] for r in good])
    return dict(
        n=len(good),
        handCount=len({r["seed"] for r in good}),
        meanStartAbs=float(abs(start).mean()),
        meanEndAbs=float(abs(end).mean()),
        meanDuration=float(duration.mean()),
        medianWait=float(np.median(wait)),
        errors=int((abs(duration) >= 0.5).sum()),
        persistIfStartFixed=int(((abs(duration) >= 0.5) & (abs(end) >= 0.5)).sum()),
        earlyEnd=int((end <= -0.5).sum()),
        lateEnd=int((end >= 0.5).sum()),
    )


def transfer(rows):
    group = [r for r in rows if r["T"] is not None and "predictions" in r]
    by = {}
    for r, date in zip(group, dates(group)[:, 4]):
        by.setdefault(r["seed"], {})[r["group"]] = (date, r["196"])
    pairs = [p for p in by.values() if len(p) == 2]
    diff = np.array([p[1][0] - p[0][0] for p in pairs])
    return dict(
        bothTracked=len(diff),
        meanSignedGammaMinusHill=float(diff.mean()),
        meanAbsoluteDifference=float(abs(diff).mean()),
        gapsAtLeastHalf=int((abs(diff) >= 0.5).sum()),
        twoReports=sum(bool(p[1][1] and p[0][1]) for p in pairs),
        oneReport=sum(bool(p[0][1]) != bool(p[1][1]) for p in pairs),
    )


def main():
    rows = read(ROOT / "Lecturas.json")
    more = read(ROOT / "Transferencia.json")
    arms = read(ROOT / "Brazos.json")["groups"]["estres"]
    trial = [
        r
        for r in rows
        if r["bank"] == "estres" and r["T"] is not None and "predictions" in r
    ]
    check = abs(dates(trial) - np.array([r["T"] for r in trial])[:, None]).mean(0)
    assert np.allclose(
        check,
        [
            arms[k]["conditionalMAE"]
            for k in ["estrecho", "amplio", "estrechoCoste", "amplioCoste", "mezcla"]
        ],
    )
    metrics = dict(factorial=factors(rows), shape=transfer(more))
    for name, subset in [
        ("total", rows),
        ("slow", [r for r in rows if r["bank"] == "estres"]),
        ("transfer", more),
    ]:
        metrics[name] = {k: component(subset, k) for k in ["178", "182", "190", "196"]}
        metrics[name]["route"] = dict(
            Counter(r["route196"] for r in subset if r["T"] is not None)
        )
    out = ROOT / "Diagnostico.json"
    if out.exists():
        assert read(out) == metrics
    else:
        out.write_text(
            json.dumps(metrics, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        )
    print("Diagnóstico verificado")


if __name__ == "__main__":
    main()
