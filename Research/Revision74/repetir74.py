"""Relectura individual de decisiones originales y de contrafactuales afectados por 74B."""

import csv
import sys

import cv2 as cv
import torch
from capas66 import save, sha

from banco74 import HERE, HOME
from base74 import path, read
from gemelos74 import OUT
from intervencion74 import summarize
from lector_b74 import LectorB74
from politica_b74 import FROZEN


def interventions(reader):
    pairs = read(HERE / "Intervencion.json")["pairs"]
    changed = []
    for p in pairs:
        for k in ("original", "debil", "rebote"):
            row = p[k]
            if row["reason"] != "adicional":
                continue
            src = (
                HOME / p["group"] / p["name"] / "clips" if k == "original" else OUT / k
            )
            obs = reader.analizar(src / (p["key"] + ".mp4"))
            assert (
                not obs["original73"] and abs(obs["first74"]["t90"] - row["t"]) < 1 / 30
            )
            if not obs["event"]:
                row.update(t=None, onset=None, at=None, reason=obs["reason74"])
            changed.append(
                {
                    "mode": k,
                    "key": p["key"],
                    "retained": bool(obs["event"]),
                    "trials": obs["simulations"],
                }
            )
    a = {k: summarize(pairs, k) for k in ("rebote", "debil")}
    print(changed)
    save(
        HERE / "IntervencionB.json",
        {"summary": a, "pairs": pairs, "affected": changed, "policy": sha(FROZEN)},
    )


def repeat(reader):
    out = []
    with (HERE / "ComparacionB.csv").open() as f:
        table = list(csv.DictReader(f))
    for g in ("mixto", "lento", "confirmacion"):
        for name in ("examen", "replica"):
            data = [r for r in table if r["group"] == g and r["name"] == name]
            assert data
            source = {r["key"]: r for r in read(path(g, name))}
            folder = HOME / g / name
            targets = [r for r in data if r["74A_seconds"] and not r["73B_seconds"]]
            # Añadir dos lecturas previas y dos controles por bloque, sin elegirlos por el error.
            targets += [
                r for r in data if r["73B_valid"] == "True" and r["seen"] == "True"
            ][:2]
            targets += [
                r
                for r in data
                if not r["T"] and not r["74A_seconds"] and r["seen"] == "True"
            ][:2]
            for r in targets:
                key = r["key"]
                meta = next(
                    m for m in read(folder / (r["seed"] + ".json")) if m["key"] == key
                )
                file = folder / "clips" / (key + ".mp4")
                assert sha(file) == meta["sha"]
                # Fijar la entrada previa de 71 para aislar la reproducción del nuevo lector.
                o = reader.analizar(file, previo=source[key]["first"])
                diffs = {}
                for field, k in (
                    ("original73", "73B_seconds"),
                    ("first74", "74A_seconds"),
                    ("event", "74_seconds"),
                ):
                    assert bool(o[field]) == bool(r[k]), (field, key, r[k], o[field])
                    if o[field]:
                        diffs[field] = abs(o[field]["t90"] - float(r[k]))
                        assert diffs[field] < 1 / 30
                out.append(
                    {
                        "group": g,
                        "name": name,
                        "key": key,
                        "reason": o["reason74"],
                        "delta": diffs,
                    }
                )
            print(g, name, len(targets), flush=True)
    token = {"t90": 1.3}
    assert (
        reader.medir(None, None, previo=token) is token
        and reader.medir(None, None, previo=None) is None
        and not reader.enabled
    )
    save(
        HERE / "Relectura.json",
        {"rows": out, "policy": sha(FROZEN), "sameService": True},
    )


if __name__ == "__main__":
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    (interventions if "--gemelos" in sys.argv else repeat)(LectorB74())
