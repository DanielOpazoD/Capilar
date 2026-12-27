"""Reproducción complementaria de la referencia en las 256 manos, tras el análisis de incrementos."""

import csv
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import torch
from capas66 import save
from evaluar61 import score

import comparar69
from banco69 import HERE, OUT, ROOT, SETS
from banco_lectura69 import read
from comparar69 import load, prior
from confirmar69 import FRESH, guard, proposal
from contrastar69 import init
from decision69 import checked
from evaluar69 import boot, metrics


def rerun():
    raw = ROOT / "confirmacion"
    torch.set_num_threads(2)
    trackers = [load(i) for i in range(3)]
    for name, ids in FRESH.items():
        alias = "examen" if name == "serieA" else "replica"
        full = raw / (alias + "-completo.json")
        if full.exists():
            continue
        start = time.monotonic()
        with (
            patch.object(comparar69, "ROOT", raw),
            patch.object(comparar69, "CACHE", raw / "censo"),
            patch.dict(SETS, {alias: ids}),
        ):
            with ProcessPoolExecutor(14, initializer=init, initargs=(alias, ids)) as pool:
                prior(alias, pool, trackers)
        (raw / (alias + "-previo.json")).replace(full)
        print(name, round(time.monotonic() - start), flush=True)


def measure():
    rule = checked()
    results = {}
    combined = []
    for name in FRESH:
        alias = "examen" if name == "serieA" else "replica"
        base = read(ROOT / f"confirmacion/{alias}-completo.json")
        prev = {r["key"]: r["event"] for r in read(ROOT / (name + "-previo.json"))}
        batch = []
        for r, b, v in zip(
            read(ROOT / (name + ".json")), base, read(ROOT / (name + "-votos.json")), strict=True
        ):
            assert r["key"] == b["key"] == v["key"]
            orig = b["event"]
            if r["key"] in prev:
                old = prev[r["key"]]
                assert (orig is None) == (old is None)
                if old:
                    assert abs(old["t90"] - orig["t90"]) < 0.001
            cand = proposal(v["nuevo"], rule)[0]
            if cand:
                assert r["key"] in prev
            new = orig if orig else cand
            a, e = score(r, orig), score(r, new)
            batch.append(
                dict(
                    r=r,
                    base=a,
                    new=e,
                    fresh=e["fp"] and not a["fp"],
                    extra=bool(cand and not orig),
                    name=name,
                )
            )
        results[name] = dict(**metrics(batch), ci=boot(batch))
        combined += batch
    results["total"] = dict(**metrics(combined), ci=boot(combined))
    for k, d in results.items():
        previous = read(HERE / "Confirmacion.json")[k]["B"]
        assert d["added"] == previous["added"] and d["newFP"] == previous["fp"]
    save(HERE / "Completo.json", results)
    with (OUT / "Banco-independiente.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "serie",
                "mano",
                "clip",
                "guante",
                "presion_s",
                "caso",
                "real_s",
                "anterior_s",
                "con_69B_s",
                "error_abs_s",
                "nuevo_FP",
                "FP_anterior",
                "FP_con_69B",
                "cifra_agregada",
            ]
        )
        for i in combined:
            r = i["r"]
            w.writerow(
                [
                    i["name"],
                    r["seed"],
                    r["key"],
                    int(r["glove"]),
                    r["pressure"],
                    r["case"],
                    r["T"],
                    i["base"]["seconds"],
                    i["new"]["seconds"],
                    i["new"]["error"],
                    int(i["fresh"]),
                    int(i["base"]["fp"]),
                    int(i["new"]["fp"]),
                    int(i["extra"]),
                ]
            )
    print(results["total"])


if __name__ == "__main__":
    guard()
    if "--omitir" not in sys.argv:
        rerun()
    measure()
