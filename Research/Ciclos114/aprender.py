"""Ajuste del riesgo local. Solo 96–107 intervienen en las regresiones."""

import numpy as np
from historial import ROOT, write, read, HISTORY, DEV, metadata, bundle, stats
from r117.riesgo import train, propose
from politica import stages


def describe(rows, events):
    slow = np.array([(r["T"] or 0) >= 6 for r in rows])
    return dict(
        all=stats(rows, events),
        slow=stats(
            [r for r, j in zip(rows, slow) if j], [r for r, j in zip(events, slow) if j]
        ),
    )


def fit():
    rows, data = bundle(HISTORY, [110, 111])
    origin, anchor, graph, start = metadata(rows)
    t = np.array([r["T"] or -1 for r in rows])
    shifts = np.array([r["start"] - r["onset"] for r in rows])
    observable = (t > 0) & (t + shifts <= 9.9)
    banks = np.array([r["bank"] for r in rows])
    models, oof = train(data, t, banks, observable)
    pred = propose(data, models, oof)
    q, band, ok = [pred[j] for j in ("q", "band", "ok")]
    controls = ok & ~observable & np.array([not x for x in graph])
    peak = q[controls].max(initial=0.0)
    limits = [
        float(max(1.2, peak - 1.5, q[controls & (band == j)].max(initial=0.0)))
        for j in range(3)
    ]
    table = []
    for margin in (2.0, 1.0, 0.5):
        for blend in (0.0, 0.35, 0.65, 1.0):
            p = dict(cuts=[x + margin for x in limits], blend=blend)
            events = stages(origin, anchor, graph, start, data, p, pred)[0]["event"]
            table.append(dict(policy=p, **describe(rows, events)))
    baseline = describe(rows, anchor)

    def allowed(v):
        for g in ("all", "slow"):
            a, b = v[g], baseline[g]
            if (
                a["new82"]
                or a["new85"]
                or a["hit"] < b["hit"]
                or a["valid"] < b["valid"]
                or a["mae"] > b["mae"]
                or a["hit"] * b["valid"] < b["hit"] * a["valid"]
            ):
                return False
        return True

    candidates = [v for v in table if allowed(v)]
    best = max(
        candidates or table,
        key=lambda v: (
            -(v["all"]["new82"] + v["all"]["new85"]),
            v["all"]["hit"]
            + v["slow"]["hit"]
            - 100 * v["all"]["mae"]
            - 45 * v["slow"]["mae"],
        ),
    )
    summary = dict(
        baseline=baseline,
        policies=table,
        eligible=len(candidates),
        chosen=best,
        limits=limits,
    )
    p = dict(models=models, **best["policy"])
    print("folds", len(candidates), best, flush=True)
    write(ROOT / "r117/Ajuste.json", summary)
    write(ROOT / "r117/Politica.json", p)


def holdout(with116):
    p = read(ROOT / "r117/Politica.json")
    summary = {}
    for name, keys in [("dev", DEV[:4]), ("stress", ["estres"]), ("drift", ["deriva"])]:
        rows, data = bundle(keys, [110, 111] + ([116] if with116 else []))
        a, b, c, s = metadata(rows)
        events = stages(a, b, c, s, data, p)[0]
        summary[name] = {
            k: describe(rows, v)
            for k, v in dict(origin=a, anchor=b, graph=c, **events).items()
        }
        print(name, summary[name]["event"], flush=True)
    write(ROOT / "r117" / ("Desarrollo.json" if with116 else "Sin116.json"), summary)


if __name__ == "__main__":
    import sys

    if "--con116" in sys.argv:
        holdout(True)
    else:
        fit()
        holdout(False)
