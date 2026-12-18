"""Lecturas ganadas con cobertura incremental exacta. No imputar la cobertura anterior en casos sin cambio."""

import sys
from concurrent.futures import ProcessPoolExecutor
from shutil import copyfile
from unittest.mock import patch

import torch
from banco68 import ROOT as OLD
from capas66 import save, sha
from evaluar61 import score, stats

import comparar69
from banco69 import HERE, OUT, ROOT, SETS
from banco_lectura69 import read
from comparar69 import load, pool_init, prior
from confirmar69 import FRESH, direct, guard, proposal
from decision69 import checked, decide
from evaluar69 import GROUPS, export, metrics, pair


def init(name, ids):
    pool_init()
    SETS[name] = ids
    comparar69.ROOT = ROOT / "confirmacion"


def include(name, rule):
    meta = read(ROOT / (name + ".json"))
    votes = read(ROOT / (name + "-votos.json"))
    selected = set()
    for r, v in zip(meta, votes, strict=True):
        assert r["key"] == v["key"]
        if decide(v["nuevo"], rule)[0] is not None:
            selected.add(r["seed"])
    # Manos ancla adicionales para que el banco anterior incluya observaciones, aun con muy pocas propuestas.
    ids = sorted(selected | set(FRESH[name][:4]))
    alias = "examen" if name == "serieA" else "replica"
    print(name, len(selected), "manos con propuesta", len(ids), "a reproducir", flush=True)
    torch.set_num_threads(2)
    trackers = [load(i) for i in range(3)]
    raw = ROOT / "confirmacion"
    with (
        patch.object(comparar69, "ROOT", raw),
        patch.object(comparar69, "CACHE", raw / "anterior"),
        patch.dict(SETS, {alias: ids}),
    ):
        with ProcessPoolExecutor(8, initializer=init, initargs=(alias, ids)) as pool:
            prior(alias, pool, trackers)
    copyfile(raw / (alias + "-previo.json"), ROOT / (name + "-previo.json"))


def increment(name, rule):
    meta = read(ROOT / (name + ".json"))
    votes = read(ROOT / (name + "-votos.json"))
    b = {r["key"]: r["event"] for r in read(ROOT / (name + "-previo.json"))}
    chosen = []
    for r, v in zip(meta, votes, strict=True):
        assert r["key"] == v["key"]
        p = v["nuevo"]
        a = decide(p, rule)[0]
        e = proposal(p, rule)[0]
        assert (not e or e == a) and (not a or r["key"] in b)
        old = b.get(r["key"])
        chosen.append((r, a, e, old))
    return chosen


def delta(items):
    result = {}
    for version, k in (("A", 1), ("B", 2)):
        single = stats([(a[0], score(a[0], a[k])) for a in items])
        gains = [(a[0], score(a[0], a[k])) for a in items if a[k] and not a[3]]
        more = stats(gains)
        newFP = more["fp"]
        n = single["crossings"]
        result[version] = dict(
            alone=single,
            added=more,
            pp=100 * more["valid"] / n,
            ppHit=100 * more["hit"] / n,
            fp=newFP,
            slow=sum(s["valid"] and r["case"] == "lento" for r, s in gains),
            glove=sum(s["valid"] and r["glove"] for r, s in gains),
            extended=sum(s["valid"] and r["pressure"] >= 5 for r, s in gains),
            upper95byHand=(1 - 0.05 ** (6 / len(items))) if newFP == 0 else None,
        )
    return result


def exploratory(rule):
    items = []
    names = {}
    for label, group in GROUPS.items():
        rows = []
        for name in group:
            for i, v in zip(pair(name, rule), read(ROOT / (name + "-votos.json")), strict=True):
                assert i["r"]["key"] == v["key"]
                if i["extra"] and not direct(v["nuevo"]):
                    i.update(
                        trial=i["prev"], extra=False, new=i["base"], fresh=False, why="verde débil"
                    )
                rows.append(i)
        names[label] = metrics(rows)
        items.extend(rows)
    names["nuevas"] = metrics(items[:2112])
    names["historicas"] = metrics(items[2112:])
    names["total"] = metrics(items)
    # Comparar también contra 68 en la misma regresión. Era candidato y no había sustituido a 67.
    old = sum(
        [
            read(OLD / (name[2:] + "-lecturas.json"))
            for g in ("historia1", "historia2")
            for name in GROUPS[g]
        ],
        [],
    )
    assert [x["key"] for x in old] == [x["r"]["key"] for x in items[2112:]]
    names["referencia68"] = stats([(v, v["color"]) for v in old])
    export(items, "Exploracion-69B.csv")
    return names


def run():
    guard()
    rule = checked()
    torch.set_num_threads(2)
    if "--anteriores" in sys.argv:
        for name in FRESH:
            include(name, rule)
        return
    all_items = []
    summary = {}
    for name in FRESH:
        current = increment(name, rule)
        summary[name] = delta(current)
        all_items += current
    assert len(all_items) == 1536
    oldhash = {r["sha"] for name in SETS for r in read(ROOT / f"{name}.json")}
    newhash = {a[0]["sha"] for a in all_items}
    assert len(newhash) == len(all_items) and not oldhash.intersection(newhash)
    summary["total"] = delta(all_items)
    summary["exploratory"] = exploratory(rule)
    summary["confirmed"] = bool(
        summary["total"]["B"]["alone"]["fp"] == 0
        and summary["total"]["B"]["added"]["hit"] > 0
        and summary["total"]["B"]["added"]["mae"] < 0.5
    )
    summary["sha"] = sha(HERE / "CierreB.json")
    save(HERE / "Confirmacion.json", summary)
    import csv

    with (OUT / "Confirmacion-69B.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "mano",
                "clip",
                "tipo",
                "presion_s",
                "T90_real_s",
                "propuesta_A",
                "propuesta_B",
                "nueva_B",
                "error_nueva_B",
                "FP_nuevo_B",
            ]
        )
        for r, a, e, old in all_items:
            new = e if not old else None
            q = score(r, new)
            writer.writerow(
                [
                    r["seed"],
                    r["key"],
                    r["case"],
                    r["pressure"],
                    r["T"],
                    (a or {}).get("t90"),
                    (e or {}).get("t90"),
                    q["seconds"],
                    q["error"],
                    int(q["fp"]),
                ]
            )
    print(summary["total"], flush=True)


if __name__ == "__main__":
    run()
