"""Comparación por identidad con las horas de emisión originales, incluso en revisiones."""

import csv
from collections import Counter

import numpy as np
from capas66 import save, sha
from evaluar61 import score, stats

from bancos76 import HERE, NEW  # isort: skip
from bancos75 import HERE as PREVIOUS
from base74 import read
from evaluar75 import interval
from politica76 import FROZEN, decide, verify

from archivo76 import DEV, GROUPS, PAST
from predecir76 import rows
from selector76 import audit, choose

LABELS = ("74B", "75C", "76")
TYPES = ("ordinarios", "temprana", "reto")


def evaluate(g):
    data = rows(g)
    for r in data:
        old = r["before"]
        r["75C"] = score(r, old)
        assert r["75C"] == r.pop("75") and r["74B"] == score(r, r["event"])
        route = choose(r["x"], r["d"], r["z"]) if r["z"] else None
        new, why = decide(old, r["q"], r["x"], r["d"], r["judge"], r["z"], route)
        if old:
            assert new and (old["at"], old["onset"]) == (new["at"], new["onset"])
        elif new:
            assert (
                new["at"] == r["q"]["start"] + 9.90 and new["onset"] == r["q"]["start"]
            )
        if new:
            assert 0.0 < new["t90"] <= 10.0 and new["at"] >= new["onset"]
        r.update(new=new, why=why, route=route)
        r["76"] = score(r, new)
    return data


def ordinary(r):
    return r["name"] not in TYPES[1:]


def report(data, boot=False):
    def metric(key, items):
        return stats([(r, r[key]) for r in items])

    pos = [r for r in data if r["T"]]
    out = {k: metric(k, data) for k in LABELS}
    more = [r for r in data if not r["before"] and r["new"]]
    out.update(
        added=metric("76", more),
        existing=metric("76", [r for r in data if r["before"]]),
        profiles=sum(bool(r["z"]) for r in pos),
        gained=sum(r["76"]["hit"] and not r["75C"]["hit"] for r in data),
        lost=sum(r["75C"]["hit"] and not r["76"]["hit"] for r in data),
        newFP=[
            (r["group"], r["name"], r["key"])
            for r in data
            if r["76"]["fp"] and not r["75C"]["fp"]
        ],
        against74=[
            (r["group"], r["name"], r["key"])
            for r in data
            if r["76"]["fp"] and not r["74B"]["fp"]
        ],
        declines=dict(Counter(r["why"] for r in pos if not r["new"])),
    )
    if boot:
        out["interval95"] = interval(
            [
                {
                    "group": r["group"],
                    "seed": r["seed"],
                    "T": r["T"],
                    "74B": r["75C"],
                    "75": r["76"],
                }
                for r in data
            ]
        )
    return out


def split(data, boot=False):
    return {
        k: report(
            [r for r in data if ("ordinarios" if ordinary(r) else r["name"]) == k],
            boot and k == "ordinarios",
        )
        for k in TYPES
    }


def measure_pairs(data):
    data = [r for r in data if ordinary(r)]
    pairs = []
    for i in range(0, len(data), 6):
        a = data[i : i + 6]
        assert len(a) == 6 and len({(r["group"], r["name"], r["seed"]) for r in a}) == 1
        for j in (0, 2):
            p, n = a[j : j + 2]
            assert p["T"] and n["case"] == "parada" and n["T"] is None
            pairs.append((p, n))

    def compute(items):
        both = [(p, n) for p, n in items if p["z"] and n["z"]]

        def count(x, k):
            v = [p[x][k] - n[x][k] for p, n in both]
            return dict(
                ordered=sum(g > 0 for g in v),
                tied=sum(g == 0 for g in v),
                median=float(np.median(v)) if v else None,
            )

        return dict(
            n=len(items),
            analyzed=len(both),
            old=count("d", "vote"),
            vote=count("z", "vote"),
            spatial=count("z", "shape"),
            gradient=count("z", "gradient"),
            bothEmitted=sum(bool(p["new"]) and bool(n["new"]) for p, n in items),
        )

    return dict(
        all=compute(pairs), slow=compute([(p, n) for p, n in pairs if p["T"] >= 6])
    )


def clocks(data):
    cases = [dict(r, **{"75": r["75C"]}) for r in data if r["z"] and r["T"]]
    return {
        "all": audit(cases),
        "slow": audit([r for r in cases if r["T"] >= 6]),
        "fast": audit([r for r in cases if r["T"] < 6]),
    }


def flatten(r):
    flat = {
        k: r[k]
        for k in (
            "group",
            "name",
            "seed",
            "key",
            "case",
            "glove",
            "mode",
            "start",
            "T",
            "reason",
            "why",
        )
    }
    for key in LABELS:
        flat.update({key + "_" + k: v for k, v in r[key].items()})
    for k in ("onset", "at", "reviewAt"):
        flat[k] = (r["new"] or {}).get(k)
    if r["z"]:
        z = r["z"]
        for k in (
            "vote",
            "shape",
            "gradient",
            "minVote",
            "minShape",
            "minMap",
            "maxUpper",
            "maxTime",
            "upper",
            "tail",
            "maxTail",
            "terminal",
            "spread",
            "fail",
            "t",
            "center",
            "edge",
            "light",
            "slope",
            "split",
        ):
            flat[k] = z[k]
        for i, t in enumerate(z["clock"]):
            flat[f"clock{i}"] = t
            flat[f"weight{i}"] = r["route"]["weights"][i]
        for k in ("t", "selected", "pick", "mix", "offset"):
            flat["route_" + k] = r["route"][k]
    return flat


def criterion(o, key):
    a, b = o[key], o["76"]
    return dict(
        coverage=b["valid"] > a["valid"],
        hits=b["hit"] > a["hit"],
        precision=b["precision"] >= a["precision"],
        mae=b["mae"] <= a["mae"],
    )


def main():
    verify()
    source = {g: evaluate(g) for g in GROUPS}
    results = {g: split(v, g in NEW) for g, v in source.items()}
    baseline = read(PREVIOUS / "ResultadosC.json")["groups"]
    past = sum([source[g] for g in (*DEV, *PAST)], [])
    assert len(past) == 39392
    for g in (*DEV, *PAST):
        for k in TYPES:
            for label in LABELS[:2]:
                assert results[g][k][label] == baseline[g][k][label], (g, k, label)
    new = sum([source[g] for g in NEW], [])
    assert len(new) == 3584
    seeds = {r["seed"] for r in new}
    assert len(seeds) == 320 and not seeds.intersection(r["seed"] for r in past)
    data = past + new
    assert len({(r["group"], r["name"], r["key"]) for r in data}) == len(data)
    for g, (base, n) in NEW.items():
        assert {r["seed"] for r in source[g]} == {
            base + i + 1000 * j for j in range(2) for i in range(n)
        }
        b = results[g]
        assert (
            b["ordinarios"]["76"]["crossings"] == 4 * n
            and b["ordinarios"]["76"]["controls"] == 8 * n
        )
        assert (
            b["temprana"]["76"]["controls"] == 4 * n
            and b["reto"]["76"]["controls"] == 32 * n // 5
        )
    results["nuevas"] = split(new, True)
    results["desarrollo"] = split(sum([source[g] for g in DEV], []))
    results["anteriores"] = split(sum([source[g] for g in PAST], []))
    checks = {
        g: {key: criterion(results[g]["ordinarios"], key) for key in LABELS[:2]}
        for g in NEW
    }
    safe = not any(
        b["newFP"] or b["against74"] for g in GROUPS for b in results[g].values()
    )
    passed = safe and all(all(v.values()) for g in checks.values() for v in g.values())
    bands = {
        name: report([r for r in new if r["T"] and low <= r["T"] < high])
        for name, low, high in (
            ("<3", 0, 3),
            ("3–6", 3, 6),
            ("6–8", 6, 8),
            ("8–10", 8, 10),
        )
    }
    for value in (True, False):
        bands["guante" if value else "sin guante"] = report(
            [r for r in new if ordinary(r) and bool(r["glove"]) == value]
        )
    extra = {g: clocks(source[g]) for g in NEW}
    extra["nuevas"] = clocks(new)
    save(
        HERE / "Resultados.json",
        dict(
            policy=sha(FROZEN),
            passed=passed,
            safe=safe,
            checks=checks,
            groups=results,
            profiles=extra,
            pairs=measure_pairs(new),
            bands=bands,
        ),
    )
    flat = [flatten(r) for r in data]
    with (HERE / "Comparacion.csv").open("w", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for r in flat for k in r))
        )
        w.writeheader()
        w.writerows(flat)
    print("seguridad", safe, "aprobado", passed, checks)
    for g in (*NEW, "nuevas", "anteriores", "desarrollo"):
        a = results[g]["ordinarios"]
        print(
            g,
            [
                (k, a[k]["valid"], a[k]["hit"], a[k]["fp"], round(a[k]["mae"], 4))
                for k in LABELS
            ],
            [len(results[g][k]["newFP"]) for k in TYPES],
        )


if __name__ == "__main__":
    main()
