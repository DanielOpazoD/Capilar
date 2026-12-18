"""Separar las manos ya observadas del único bloque independiente de la revisión B."""

import csv
import sys
import cv2 as cv
import torch
from capas66 import save, sha
from evaluar61 import score, stats
from bancos76 import HERE, HOME, NEW  # isort: skip
from replica76 import GROUP, register

MAIN = tuple(NEW)
register()
from archivo76 import DEV, PAST  # noqa: E402
from base74 import read  # noqa: E402
from evaluar76 import LABELS, TYPES, criterion, evaluate, flatten, ordinary, split  # noqa: E402
from politica_b76 import FROZEN, extend, verify  # noqa: E402
from predecir76 import main as predict  # noqa: E402


def additional(g):
    rows = evaluate(g)
    for r in rows:
        old = r["new"]
        e, v = extend(old, r["q"], r["x"], r["d"], r["judge"], r["z"], r["route"])
        if old:
            assert e is old and v is None
        if v:
            assert (
                not old
                and e["onset"] == r["q"]["start"]
                and e["at"] == e["onset"] + 9.90
            )
        r.update(final=e, branch=v)
        r["76B"] = score(r, e)
    return rows


def result(rows, boot=False):
    ref = split(rows, boot)
    updated = split(
        [
            dict(r, new=r["final"], why=r["branch"] or r["why"], **{"76": r["76B"]})
            for r in rows
        ],
        boot,
    )
    for k in TYPES:
        v = updated[k]
        v["76B"] = v.pop("76")
        v["76"] = ref[k]["76"]
        v["onlyB"] = stats(
            [
                (r, r["76B"])
                for r in rows
                if r["branch"] and ("ordinarios" if ordinary(r) else r["name"]) == k
            ]
        )
        if boot and k == "ordinarios":
            v["interval76"] = ref[k]["interval95"]
    return updated


def test(rows):
    from lector_b76 import LectorB76

    torch.set_num_threads(2)
    cv.setNumThreads(1)
    reader = LectorB76()
    token = {"t90": 2.0}
    assert (
        not reader.enabled
        and reader.medir(None, None, previo=token) is token
        and reader.medir(None, None, previo=None) is None
    )
    log = []
    for g in (*MAIN, GROUP):
        for name in ("examen", "replica"):
            items = [r for r in rows if r["name"] == name and r["group"] == g]
            seq = [r for r in items if r["branch"] or (r["new"] and not r["before"])]
            if g == GROUP:
                seq += [r for r in items if r["before"] and r["z"]][:2]
                seq += [r for r in items if not r["final"] and r["z"]][:2]
            folder = HOME / g / name
            prior = {
                a["key"]: a["first"] for a in read(HOME / "series" / f"{g}-{name}.json")
            }
            for r in seq:
                key = r["key"]
                p = folder / "clips" / (key + ".mp4")
                meta = next(
                    m for m in read(folder / f"{r['seed']}.json") if m["key"] == key
                )
                assert sha(p) == meta["sha"]
                row = reader.analizar(p, previo=prior[key])
                assert row["branchB76"] == r["branch"] and bool(row["event"]) == bool(
                    r["final"]
                )
                delta = (
                    abs(row["event"]["t90"] - r["final"]["t90"]) if r["final"] else 0.0
                )
                assert delta < 1 / 30
                log.append(dict(group=g, key=key, delta=delta, route=r["branch"]))
    save(HERE / "RelecturaB.json", dict(policy=sha(FROZEN), clips=log))


def export(data):
    def record(r):
        v = flatten(r)
        v.update({"76B_" + k: a for k, a in r["76B"].items()})
        v.update(variant=r["branch"], atB=r["final"]["at"] if r["final"] else None)
        return v

    subset = [record(r) for r in data if r["group"] == GROUP or r["branch"]]
    with (HERE / "ComparacionB.csv").open("w", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for v in subset for k in v))
        )
        w.writeheader()
        w.writerows(subset)


def main():
    verify()
    if "--predict" in sys.argv:
        predict([GROUP])
    source = {g: additional(g) for g in (*DEV, *PAST, *MAIN, GROUP)}
    current = source[GROUP]
    previous = sum([source[g] for g in (*DEV, *PAST, *MAIN)], [])
    known = sum([source[g] for g in MAIN], [])
    assert len(current) == 1344 and len(previous) == 42976
    assert {r["seed"] for r in current} == {
        3420001 + i * 1000 + j for i in range(2) for j in range(60)
    }
    assert not {r["seed"] for r in current} & {r["seed"] for r in previous}
    data = previous + current
    assert len({(r["group"], r["name"], r["key"]) for r in data}) == 44320
    a = {g: result(items, g == GROUP) for g, items in source.items()}
    baseline = read(HERE / "Resultados.json")["groups"]
    for g in (*DEV, *PAST, *MAIN):
        for k in TYPES:
            for label in LABELS:
                assert a[g][k][label] == baseline[g][k][label]
    a["examen76"] = result(known)
    a["observadas"] = result(previous)
    s = a[GROUP]["ordinarios"]
    assert s["76B"]["controls"] == 480 and s["76B"]["crossings"] == 240
    assert (
        a[GROUP]["temprana"]["76B"]["controls"] == 240
        and a[GROUP]["reto"]["76B"]["controls"] == 384
    )
    fp = [
        (r["group"], r["name"], r["key"])
        for r in data
        if r["76B"]["fp"] and not (r["75C"]["fp"] and r["74B"]["fp"])
    ]
    checks = {
        k: criterion(dict(s, **{"76": s["76B"], "ref": s[k]}), "ref") for k in LABELS
    }
    passed = not fp and all(all(checks[k].values()) for k in LABELS[:2])
    save(
        HERE / "ResultadosB.json",
        dict(policy=sha(FROZEN), passed=passed, checks=checks, newFP=fp, groups=a),
    )
    export(data)
    print("aprobado", passed, "falsos nuevos", len(fp), flush=True)
    for g in ("observadas", "examen76", GROUP):
        z = a[g]["ordinarios"]
        print(
            g,
            [
                (k, z[k]["valid"], z[k]["hit"], z[k]["fp"], round(z[k]["mae"], 4))
                for k in (*LABELS, "76B")
            ],
            flush=True,
        )
    test(known + current)


if __name__ == "__main__":
    main()
