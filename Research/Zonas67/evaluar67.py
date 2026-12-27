"""Comparación emparejada. Un caso nuevo nunca puede borrar el error de otro caso."""

import csv
import sys

import numpy as np
from evaluar61 import score

from banco67 import OUT, ROOT, save
from relevo67 import POLICY, apply, manifest, proposals, read, reader, source


def metrics(rows, k):
    v = [r[k] for r in rows]
    err = [a["error"] for a in v if a["valid"]]
    yes = sum(r["T"] is not None for r in rows)
    hit = sum(a["hit"] for a in v)
    fp = sum(a["fp"] for a in v)
    early = sum(a["early"] for a in v)
    neg = len(v) - yes
    return dict(
        total=len(v),
        crossings=yes,
        controls=neg,
        valid=len(err),
        hit=hit,
        fp=fp,
        early=early,
        falseControl=fp - early,
        falseRate=(fp - early) / neg if neg else None,
        coverage=len(err) / yes if yes else None,
        precision=hit / len(err) if err else None,
        yieldHits=hit / yes if yes else None,
        mae=float(np.mean(err)) if err else None,
        p90=float(np.percentile(err, 90)) if err else None,
    )


def pair(rows):
    return {k: metrics(rows, k) for k in ["base", "zonas", "fijo"]}


def bootstrap(rows):
    # Todas las variantes de la mano permanecen juntas durante cada remuestreo.
    by = {}
    for r in rows:
        v = by.setdefault(r["seed"], np.zeros(6))
        a, b = r["base"], r["zonas"]
        v += [
            r["T"] is not None,
            r["T"] is None,
            int(b["valid"]) - int(a["valid"]),
            int(b["hit"]) - int(a["hit"]),
            int(b["fp"]) - int(a["fp"]),
            b["early"] and not a["early"],
        ]
    x = np.stack(list(by.values()))
    rep = np.random.default_rng(67312).integers(len(x), size=(10000, len(x)))
    res = x[rep].sum(1)

    def interval(j):
        return np.quantile(res[:, j] / np.maximum(res[:, 0], 1), [0.025, 0.975]).tolist()

    return dict(
        hands=len(x),
        coverage=interval(2),
        hit=interval(3),
        newErrors=int(x[:, 4].sum()),
        handsNewErrors=int((x[:, 4] > 0).sum()),
        upperIfZero=1.0 - 0.05 ** (1.0 / len(x)) if not x[:, 4].sum() else None,
    )


def compare(name, rows, base, output, static, rule):
    records = []
    added = []
    for r, b, p, f in zip(rows, base, output, static, strict=True):
        assert r["key"] == b["key"]
        e = b["event"]
        new = apply(e, p, rule)
        ablation = apply(e, f, rule)
        if e:
            assert new is e and ablation is e
        x = score(r, e)
        y = score(r, new)
        record = {
            j: r[j]
            for j in (
                "key",
                "sha",
                "seed",
                "case",
                "T",
                "glove",
                "fingers",
                "start",
                "law",
                "fps",
                "crf",
                "condition",
                "reason",
            )
        }
        record.update(
            base=x,
            zonas=y,
            fijo=score(r, ablation),
            new=e is None and new is not None,
            newFP=y["fp"] and not x["fp"],
            eligible=p is not None and p["ready"],
            score=p["scores"][rule["method"]] if p else None,
            estimate=p["t"] if p else None,
            onset=p["start"] if p else None,
            at=p["at"] if p else None,
            priorOnset=e["onset"] if e else None,
            priorAt=e["at"] if e else None,
        )
        if record["new"]:
            added.append(record)
        records.append(record)
    slow = [a for a in records if a["case"] == "lento"]
    groups = dict(
        total=pair(records),
        slow=pair(slow),
        extra=pair(added),
        uncertainty=bootstrap(records),
        slowUncertainty=bootstrap(slow),
    )
    for field in ["case", "glove", "condition", "law", "fingers", "reason"]:
        groups[field] = {
            str(v): pair([a for a in records if a[field] == v])
            for v in sorted({a[field] for a in records})
        }
    groups["bands"] = {str(lo): pair([a for a in slow if lo <= a["T"] < lo + 1]) for lo in [6, 7, 8, 9]}
    # Posibilidad de separar gemelos del mismo reloj y mano. Empates valen media comparación.
    delta = []
    for i in range(0, len(records), 6):
        a, b = records[i : i + 2]
        assert a["case"] == "lento" and b["case"] == "gemelo" and a["seed"] == b["seed"]
        delta.append((a["score"] or 0.0) - (b["score"] or 0.0))
    groups["twins"] = dict(
        hands=len(delta),
        wins=sum(d > 0 for d in delta),
        ties=sum(d == 0 for d in delta),
        concordance=sum((d > 0) + 0.5 * (d == 0) for d in delta) / len(delta),
        clockOnly=0.50,
    )
    groups["extraKeys"] = [a["key"] for a in added]
    groups["newErrors"] = [a["key"] for a in records if a["newFP"]]
    groups["lost"] = [
        a["key"] for a in records if a["base"]["seconds"] is not None and a["base"] != a["zonas"]
    ]
    groups["hands"] = len(delta)
    groups["originFound"] = sum(r["onset"] is not None for r in records)
    groups["eligible"] = sum(r["eligible"] and r["base"]["seconds"] is None for r in records)
    a, b = groups["total"]["base"], groups["total"]["zonas"]
    s = groups["slow"]
    groups["pass"] = bool(
        not groups["newErrors"]
        and not groups["lost"]
        and s["zonas"]["hit"] > s["base"]["hit"]
        and s["zonas"]["valid"] > s["base"]["valid"]
        and b["mae"] is not None
        and b["mae"] <= a["mae"]
    )

    def flatten(r):
        obj = {}
        for k, v in r.items():
            if isinstance(v, dict):
                obj.update({f"{k}_{n}": value for n, value in v.items()})
            else:
                obj[k] = v
        return obj

    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / f"{name}.csv").open("w", encoding="utf-8-sig") as out:
        writer = csv.DictWriter(out, list(flatten(records[0])))
        writer.writeheader()
        writer.writerows(map(flatten, records))
    save(ROOT / (name + "-lecturas.json"), records)
    return groups


def evaluate(name):
    config = read(POLICY)
    assert manifest() == config["sources"]
    data = reader()
    a = source(name)
    b = source(name, "fijo")
    rows = read(ROOT / f"{name}.json")
    assert [r["key"] for r in a] == [r["key"] for r in b] == [r["key"] for r in rows]
    report = compare(
        name,
        rows,
        read(ROOT / f"{name}-base.json"),
        proposals(a, data),
        proposals(b, data),
        config["rule"],
    )
    save(ROOT / f"{name}-resultados.json", report)
    print(
        name,
        report["pass"],
        report["total"]["zonas"],
        report["extra"]["zonas"],
        report["twins"],
        flush=True,
    )


if __name__ == "__main__":
    for k in sys.argv[1:]:
        evaluate(k)
