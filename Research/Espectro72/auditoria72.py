"""Recontar por CSV independientemente de los acumuladores y contrastar el informe con los registros."""

import csv
from collections import Counter

import numpy as np
from capas66 import save

from banco72 import HERE, ROOT, SETS
from lotes72 import LEGACY, read
from politica_b72 import verify


def check(which):
    folder = ROOT if which == "regresion" else ROOT / "confirmacion"
    report = read(HERE / f"B-{which}.json")
    expected = report["combined"]
    with (HERE / f"B-{which}.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({v["id"] for v in rows}) == 1920
    assert len({v["mano"] for v in rows}) == 320
    assert sum(bool(v["T90_simulado"]) for v in rows) == 640
    events = [v for v in rows if v["adicional"] == "1"]
    replays = read(HERE / f"Relectura-{which}.json")
    assert {v["id"] for v in events} == {v["key"] for v in replays if v["spectralB"]}
    for key, suffix in (("base", "71"), ("A", "72A"), ("new", "72B")):
        result = expected[key]
        e = []
        fp = 0
        for v in rows:
            t = v["T90_" + suffix]
            fp += int(v["fp_" + suffix])
            if v["T90_71"]:
                assert v["T90_71"] == t
            if t:
                assert 0 < float(t) <= 10
                if not v["T90_simulado"]:
                    assert v["fp_" + suffix] == "1"
                elif v["fp_" + suffix] == "0":
                    e.append(abs(float(t) - float(v["T90_simulado"])))
        assert result["fp"] == fp and result["valid"] == len(e)
        assert result["hit"] == sum(i < 0.5 for i in e)
        np.testing.assert_allclose(result["mae"], np.mean(e), atol=1e-9)
    assert report["groups"]["reto"]["base"]["total"] == 1024
    assert all(k["newFP"] == k["added"]["fp"] for k in report["groups"].values())
    sets = {}
    for name in ("examen", "replica"):
        cases = read(folder / (name + ".json"))
        assert len(cases) == 960
        for v in cases:
            sets[v["key"]] = (v["seed"], v["sha"])
    assert set(sets) == {v["id"] for v in rows}
    out = dict(
        passed=all(report["verdict"].values()),
        decisionChecks=len(rows) * 3,
        elapsedReplays=len(replays),
        additions=len(events),
        modes=dict(Counter(v["modo"] for v in events)),
        gloves=report["segments"]["guante"]["added"]["valid"],
        removedRebounds=sum(v["spectralB"] and v.get("removed", False) for v in replays),
        retainedWithoutRebound=sum(v["spectralB"] and v.get("retainedB", False) for v in replays),
        largestDelta=max([v["difference"] for v in replays], default=None),
        errors=sorted(float(v["error_s"]) for v in events if v["error_s"]),
    )
    return out, sets


def files():
    verify()
    a, one = check("regresion")
    b, two = check("confirmacion")
    assert set(one).isdisjoint(two)
    for k in (0, 1):
        assert {row[k] for row in one.values()}.isdisjoint({row[k] for row in two.values()})
    assert {row[0] for row in two.values()}.isdisjoint(i for ids in SETS.values() for i in ids)
    previous = read(HERE / "B-regresion.json")["groups"]
    summary = {}
    for k in ("total", "controls", "crossings", "valid", "hit", "fp", "early"):
        summary[k] = {
            key: sum(previous[name][key][k] for name in LEGACY) for key in ("base", "A", "new")
        }
    sensitivity = read(HERE / "Placebo.json")["all"]
    twins = read(HERE / "Gemelos.json")["all"]
    assert sensitivity["pairs"] == twins["pairs"] == 172
    assert sensitivity["plain"]["both"] == twins["accepted"]["both"]
    assert sensitivity["plain"]["onlyOriginal"] == twins["accepted"]["onlyRebound"]
    assert sensitivity["plain"]["onlyVariant"] == twins["accepted"]["onlyPlain"]
    result = dict(
        primary=b,
        additionalControl=sensitivity["control"],
        initial=a,
        legacy=summary,
        commonVideos=0,
        commonHands=0,
        historicalGroups=len(LEGACY),
        meetsTechnicalCriteria=a["passed"] and b["passed"] and sensitivity["control"]["addedB"] == 0,
        clinical=False,
        swiftEnabled=False,
    )
    save(HERE / "Auditoria.json", result)
    with (HERE / "Rendimiento.csv").open("w", newline="", encoding="utf-8-sig") as file:
        w = csv.writer(file)
        desc = {
            "total": "Videos",
            "crossings": "Cruces",
            "controls": "Controles",
            "valid": "Cifras válidas",
            "coverage": "Cobertura",
            "hit": "Error menor de 0,5 s",
            "precision": "Fracción de aciertos entre cifras",
            "mae": "Error absoluto medio (s)",
            "p90": "Percentil 90 (s)",
            "fp": "Falsos positivos",
            "early": "Anticipos",
        }
        w.writerow(["Cohorte", "Serie", "Versión", *desc.values()])
        for name in ("confirmacion", "regresion"):
            report = read(HERE / f"B-{name}.json")
            for tag, group in (
                ("Conjunto", report["combined"]),
                *report["segments"].items(),
                *report["groups"].items(),
                *report["byMode"].items(),
            ):
                for k, version in (("base", "71"), ("A", "72A"), ("new", "72B")):
                    w.writerow([name, tag, version, *[group[k][col] for col in desc]])
    print(result)
    return result


if __name__ == "__main__":
    files()
