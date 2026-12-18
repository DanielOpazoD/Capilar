"""Solo mantener una cifra de rescate si sobrevive a 5 orígenes plausibles sin cambiar de reloj."""

import csv
import sys

import numpy as np
from evaluar61 import score

from banco67 import OUT, ROOT, save
from evaluar67 import bootstrap, metrics
from evidencias67 import features
from relevo67 import POLICY, apply, manifest, proposals, read, reader, source
from trayectoria67 import clock

OFFSETS = (-0.2, -0.1, 0.1, 0.2)


def protect(primary, shifted, rule):
    first = apply(None, primary, rule)
    if first is None:
        return None
    assert len(shifted) == 4
    events = [apply(None, o, rule) for o in shifted]
    if any(e is None for e in events):
        return None
    if np.ptp([first["t90"]] + [e["t90"] for e in events]) > 0.50:
        return None
    return {**first, "at": max([first["at"]] + [e["at"] for e in events])}


def arguments(name, r, j):
    seed = r["seed"]
    with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as a:
        x = a["rgb"][j]
    with np.load(ROOT / "pred" / f"{seed}.npz", allow_pickle=False) as a:
        z, q = a["z"][j], a["q"][j]
    return (x, z, q, clock(len(x), r["fps"])), np.load(
        ROOT / "anclas" / f"{seed}.npy", allow_pickle=False
    )[j]


def vote(args, xy, bias, data):
    return proposals(
        [
            dict(observation=features(*args, aligned=xy, shift=bias + delta))
            for delta in (0.0, *OFFSETS)
        ],
        data,
    )


def evaluate(name):
    cfg = read(POLICY)
    assert cfg["sources"] == manifest()
    rule = cfg["rule"]
    prev = read(ROOT / (name + "-lecturas.json"))
    current = read(ROOT / (name + ".json"))
    base = read(ROOT / (name + "-base.json"))
    data = reader()
    candidates = proposals(source(name), data)
    record = []
    review = []
    for i, (r, b, trial, original) in enumerate(zip(current, base, candidates, prev, strict=True)):
        assert r["key"] == b["key"] == original["key"]
        event = b["event"]
        new = event
        if not event and apply(None, trial, rule):
            assert original["new"]
            args, xy = arguments(name, r, i % 6)
            a, *more = vote(args, xy, 0.0, data)
            np.testing.assert_allclose(a["t"], trial["t"], atol=1.0e-5)
            new = protect(trial, more, rule)
            values = [a] + more
            review.append(
                dict(
                    key=r["key"],
                    seed=r["seed"],
                    case=r["case"],
                    added=bool(new),
                    times=[p["t"] if p else None for p in values],
                    passed=[bool(apply(None, p, rule)) for p in values],
                )
            )
        y = score(r, new)
        assert not event or new is event
        assert not y["fp"] or original["zonas"]["fp"]
        if new is not None:
            assert new["t90"] == original["zonas"]["seconds"]
        obj = {
            **original,
            "first": original["zonas"],
            "zonas": y,
            "new": new is not None and not event,
            "newFP": bool(y["fp"] and not original["base"]["fp"]),
            "at": new["at"] if new else None,
            "onset": new["onset"] if new else None,
        }
        record.append(obj)

    def group(rr):
        return {k: metrics(rr, k) for k in ["base", "first", "zonas"]}

    slow = [r for r in record if r["case"] == "lento"]
    report = dict(
        hands=len(record) // 6,
        total=group(record),
        slow=group(slow),
        extra=group([r for r in record if r["new"]]),
        uncertainty=bootstrap(record),
        slowUncertainty=bootstrap(slow),
        review=review,
    )
    for axis in ["glove", "case", "condition", "law", "fingers", "reason"]:
        report[axis] = {
            str(k): group([v for v in record if v[axis] == k])
            for k in sorted({v[axis] for v in record})
        }
    report["bands"] = {
        str(lo): group([v for v in slow if lo <= v["T"] < lo + 1]) for lo in [6, 7, 8, 9]
    }
    o, p = report["slow"]["base"], report["slow"]["zonas"]
    report["pass"] = bool(
        report["uncertainty"]["newErrors"] == 0
        and p["valid"] > o["valid"]
        and p["hit"] > o["hit"]
        and report["total"]["zonas"]["mae"] <= report["total"]["base"]["mae"]
    )
    save(ROOT / f"{name}-estable.json", report)
    save(ROOT / f"{name}-conservadas.json", record)

    def flat(r):
        v = {k: x for k, x in r.items() if not isinstance(x, dict)}
        for field, prefix in [("base", "base"), ("first", "inicial"), ("zonas", "estable")]:
            v.update({prefix + "_" + k: value for k, value in r[field].items()})
        return v

    with (OUT / f"{name}-estable.csv").open("w", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, list(flat(record[0])))
        writer.writeheader()
        writer.writerows(map(flat, record))
    print(name, report["pass"], report["extra"]["zonas"], flush=True)


def stress():
    name = "ajuste"
    rule = read(POLICY)["rule"]
    a = read(ROOT / "ajuste.json")
    b = read(ROOT / "ajuste-base.json")
    data = reader()
    maximum = read(ROOT / "ajuste-ancla.json")["maximum"]
    shifts = [-maximum, maximum, -0.1, 0.1]
    results = []
    for d in shifts:
        from relevo67 import extract

        trials = proposals(extract(name, shift=d), data)
        records = []
        for i, (trial, r, baseline) in enumerate(zip(trials, a, b, strict=True)):
            if baseline["event"] or not apply(None, trial, rule):
                continue
            args, xy = arguments(name, r, i % 6)
            central, *other = vote(args, xy, d, data)
            guarded = protect(central, other, rule)
            if guarded:
                records.append(score(r, guarded))
        results.append(
            dict(
                shift=d,
                added=len(records),
                fp=sum(v["fp"] for v in records),
                hits=sum(v["hit"] for v in records),
            )
        )
    save(ROOT / "Perturbaciones.json", results)
    print(results, flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        if k == "estres":
            stress()
        else:
            evaluate(k)
