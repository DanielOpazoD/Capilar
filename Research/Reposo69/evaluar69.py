"""Comparación pareada, sin acciones de ajuste. La unidad de remuestreo es una mano completa."""

import csv
import sys
from collections import Counter

import numpy as np
from banco68 import ROOT as OLD
from capas66 import save, sha
from evaluar61 import score, stats

from banco69 import HERE, OUT, ROOT, SETS
from banco_lectura69 import read, rows
from decision69 import apply, checked, decide, describe
from muestras69 import HISTORY

GROUPS = {
    "principal": ["examen"],
    "replica": ["replica"],
    "historia1": ["h-" + k for k in HISTORY[:3]],
    "historia2": ["h-" + k for k in HISTORY[3:]],
}


def physical(name):
    src = ROOT / f"puntos/{name}"
    return read(src / "index.json")


def pair(name, rule, strict=True):
    folder = OLD if name.startswith("h-") else ROOT
    raw = name.removeprefix("h-")
    if strict:
        assert (folder / (raw + "-previo.json")).exists()
    signals = physical(name)
    for (r, b, v), o in zip(rows(name), signals["rows"], strict=True):
        assert o["key"] == r["key"]
        s = v["nuevo"]
        event, reason = decide(s, rule)
        candidate = apply(b, s, rule)
        if b:
            assert candidate is b
        if event:
            assert event["at"] - event["onset"] <= 10 and event["t90"] <= 9.45
        origin = (
            float(np.linalg.norm(np.asarray(o["origin"]) - r["xy"][0]))
            if r.get("xy") and "origin" in o
            else None
        )
        e0, e1 = score(r, b), score(r, candidate)
        variants = {k: score(r, decide(v[k], rule)[0]) for k in signals["tests"]}
        ungated = None
        if s:
            a = describe(s)
            if a["logit"] > 0:
                ungated = dict(t90=a["t90"], at=s["start"] + 9.9)
        variants["libre"] = score(r, ungated)
        yield dict(
            name=name,
            r=r,
            base=e0,
            new=e1,
            prev=b,
            trial=candidate,
            extra=bool(event and not b),
            fresh=e1["fp"] and not e0["fp"],
            origin=origin,
            info=o,
            only=variants,
            why=reason if s else o["nuevo"],
            cut=describe(s)["score"] if s else None,
        )


def boot(items):
    assert len(items) % 6 == 0
    a = (
        np.array(
            [
                [
                    int(v["new"]["valid"]) - int(v["base"]["valid"]),
                    int(v["new"]["hit"]) - int(v["base"]["hit"]),
                ]
                for v in items
            ],
            float,
        )
        .reshape(-1, 6, 2)
        .sum(1)
        / 2
    )
    idx = np.random.default_rng(690426).integers(len(a), size=(4000, len(a)))
    return np.percentile(a[idx].mean(1) * 100, [2.5, 97.5], axis=0).T.tolist()


def metrics(items):
    result = {k: stats([(i["r"], i[k]) for i in items]) for k in ("base", "new")}
    result["added"] = stats([(i["r"], i["new"]) for i in items if i["extra"]])
    result["newFP"] = sum(i["fresh"] for i in items)
    return result


def phase(group):
    a = [i["info"] for i in group]
    visible = [i for i in group if i["info"]["nuevo"] == "ok"]
    old = sum(i.get("legacy", 0) for i in a)
    n = sum(i.get("precount", 0) for i in a)
    err = [abs(i["r"]["start"] - i["info"]["start"]) for i in visible]
    pos = [i["origin"] for i in visible if i["origin"] is not None]
    return dict(
        films=len(a),
        tracked=len(visible),
        legacy=old,
        badLegacy=sum(i.get("badLegacy", 0) for i in a),
        selected=n,
        bad=sum(i.get("bad", 0) for i in a),
        oldAvailableMedian=float(np.median([min(10.0, 15.75 - i["r"]["start"]) for i in group])),
        onsetMAE=float(np.mean(err)) if err else None,
        p95=float(np.percentile(err, 95)) if err else None,
        position=np.percentile(pos, [50, 95, 100]).tolist() if pos else None,
        miss=sum(d > 5.0 for d in pos),
        badCenter=sum(i["extra"] and (i["origin"] or 0) > 5.0 for i in group),
    )


def detail(items):
    r = metrics(items)
    r.update(
        deltaCI=boot(items),
        uncertaintyZeroUpper=1.0 - 0.05 ** (6 / len(items)) if not r["newFP"] else None,
        reasons=dict(Counter(i["why"] for i in items if i["r"]["T"] and not i["prev"])),
        phase=phase(items),
    )
    r["alone"] = {k: stats([(i["r"], i["only"][k]) for i in items]) for k in items[0]["only"]}
    cases = {
        "rapido": lambda r: r["case"] == "corto",
        "lento": lambda r: r["case"] == "lento",
        "final": lambda r: (r["T"] or 0) > 9,
        "guante": lambda r: r["glove"],
        "descubierto": lambda r: not r["glove"],
        "varios": lambda r: r["fingers"] > 1,
        "baja": lambda r: r.get("amplitude", 1) < 0.8,
    }
    r["strata"] = {
        k: metrics(group) for k, test in cases.items() if (group := [i for i in items if test(i["r"])])
    }
    if "pressure" in items[0]["r"]:
        r["pressure"] = {}
        for v in (1.5, 3.0, 5.0, 10.0):
            g = [i for i in items if i["r"]["pressure"] == v]
            r["pressure"][str(v)] = dict(**phase(g), **metrics(g))
    return r


def export(items, filename="Comparacion.csv"):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / filename).open("w", newline="", encoding="utf-8-sig") as out:
        w = csv.writer(out)
        w.writerow(
            [
                "serie",
                "mano",
                "id",
                "tipo",
                "guante",
                "dedos",
                "presion_s",
                "T90_real_s",
                "T90_anterior_s",
                "T90_candidato_s",
                "error_abs_s",
                "FP_anterior",
                "FP_candidato",
                "FP_nuevo",
                "agregada",
                "motivo_69",
                "error_centro_px",
                "incertidumbre_interna_s",
                "contacto_antes",
                "contacto_ahora",
            ]
        )
        for i in items:
            r = i["r"]
            o = i["info"]
            w.writerow(
                [
                    i["name"],
                    r["seed"],
                    r["key"],
                    r["case"],
                    int(r["glove"]),
                    r["fingers"],
                    r.get("pressure", 1.6),
                    r["T"],
                    i["base"]["seconds"],
                    i["new"]["seconds"],
                    i["new"]["error"],
                    int(i["base"]["fp"]),
                    int(i["new"]["fp"]),
                    int(i["fresh"]),
                    int(i["extra"]),
                    i["why"],
                    i["origin"],
                    (i["trial"] or {}).get("uncertainty"),
                    o.get("badLegacy"),
                    o.get("bad"),
                ]
            )


def print_short(name, detail):
    print(
        name,
        [
            (k, a["valid"], a["hit"], a["fp"], round(a["mae"] or 0, 3))
            for k, a in detail.items()
            if k in ("base", "new", "added")
        ],
        flush=True,
    )


def evaluate():
    rule = checked()
    allsets = {}
    report = {}
    for key, group in GROUPS.items():
        items = sum([list(pair(name, rule)) for name in group], [])
        allsets[key] = items
        result = report[key] = detail(items)
        print_short(key, result)
    allsets["nuevas"] = allsets["principal"] + allsets["replica"]
    allsets["historicas"] = allsets["historia1"] + allsets["historia2"]
    keys = set()
    seeds = set()
    hashes = set()
    for name in (*SETS.keys(), *["h-" + k for k in HISTORY]):
        path = OLD if name.startswith("h-") else ROOT
        meta = read(path / (name.removeprefix("h-") + ".json"))
        assert len(meta) == 6 * len({r["seed"] for r in meta})
        assert not seeds.intersection(r["seed"] for r in meta)
        seeds.update(r["seed"] for r in meta)
        for r in meta:
            assert r["sha"] not in hashes and r["key"] not in keys
            hashes.add(r["sha"])
            keys.add(r["key"])
    combined = allsets["nuevas"] + allsets["historicas"]
    for k in ("nuevas", "historicas"):
        report[k] = detail(allsets[k])
        print_short(k, report[k])
    total = report["total"] = metrics(combined)
    print_short("total", total)
    export(combined)

    def passed(k):
        a = report[k]
        return (
            a["newFP"] == 0
            and a["new"]["valid"] > a["base"]["valid"]
            and a["new"]["hit"] > a["base"]["hit"]
            and a["new"]["mae"] <= a["base"]["mae"]
        )

    stress = read(HERE / "Retos.json")
    recommend = (
        all(passed(k) for k in ("nuevas", "historicas"))
        and all(a["fp"] == 0 for a in stress.values())
        and report["nuevas"]["phase"]["badCenter"] == 0
    )
    save(
        HERE / "Resultados.json",
        dict(
            report=report,
            recommend=recommend,
            policy=sha(HERE / "Politica.json"),
            uniqueFiles=len(keys),
            uniqueSeeds=len(seeds),
            stress=stress,
        ),
    )
    print("Recomendar integración", recommend)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        rule = checked()
        for name in sys.argv[1:]:
            items = list(pair(name, rule))
            s = detail(items)
            print_short(name, s)
            print({k: (a["valid"], a["hit"], a["fp"]) for k, a in s["alone"].items()})
    else:
        evaluate()
