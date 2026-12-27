"""Comparación emparejada de ambas reglas. Los rechazos de 74A no pueden convertirse en cifras."""

import sys

import numpy as np
import torch
from capas66 import save, sha
from evaluar61 import score

# Registrar el bloque de confirmación antes de importar las tablas.
from confirma74 import GROUP  # isort: skip
from preparar73 import BANKS

from banco74 import HERE, HOME
from base74 import DEV, NEW, PAST, path, read
from comparar74 import records
from evaluar74 import classify, evaluate, export, write
from inferir74 import load
from politica_b74 import FROZEN, robust, verify
from sensibilidad74 import analyze


def rerun(group, name, nets):
    cases = [classify(r) for r in records(group, name)]
    extra = [r for r in cases if r["why"] == "adicional"]
    if extra:
        with np.load(path(group, name).with_suffix(".npz"), allow_pickle=False) as f:
            m = dict(zip(f["keys"], f["x"], strict=True))
            xs = np.stack([m[r["key"]] for r in extra])
        retests = analyze(nets, xs)
        for r, v in zip(extra, retests, strict=True):
            r.update(trials=v)
            if not robust(r["event"], v):
                r.update(event=None, why="dependencia de luz temprana")
    for r in cases:
        r["74A"] = r["74"]
        r["74"] = score(r, r["event"])
        assert not r["base"] or r["74A"] == r["74"]
        assert not r["74"]["fp"] or r["74A"]["fp"]
        yield r


def report(rows):
    c = evaluate(rows)
    copies = [{**r, "74": r["74A"]} for r in rows]
    from evaluar74 import summary

    c["main"]["74A"] = summary([r for r in copies if r["name"] != "reto"])["74"]
    c["stress"]["74A"] = summary([r for r in copies if r["name"] == "reto"])["74"]
    return c


def row(r):
    v = export(r)
    for k, y in r["74A"].items():
        v["74A_" + k] = y
    for i, t in enumerate(r.get("trials", ())):
        for k, y in t.items():
            v[f"light{i + 1}_{k}"] = y
    return v


def main(final):
    verify()
    torch.set_num_threads(2)
    models = load()
    groups = (*DEV, *PAST, "historico", *NEW, GROUP) if final else sys.argv[1:]
    data = {}
    cases = []
    for group in groups:
        rows = [r for name in BANKS[group][1] for r in rerun(group, name, models)]
        data[group] = report(rows)
        cases.extend(rows)
        print(
            group,
            *[
                (k, data[group]["main"][k]["valid"], data[group]["main"][k]["hit"])
                for k in ("73R", "74A", "74")
            ],
            len(data[group]["main"]["newFP"]),
            len(data[group]["stress"]["newFP"]),
            flush=True,
        )
    if final:
        for key, g in (("nuevas", NEW), ("anteriores", PAST), ("desarrollo", DEV)):
            data[key] = report([r for r in cases if r["group"] in g])
        a = data[GROUP]["main"]
        assert (
            a["74"]["crossings"] == 240
            and a["74"]["controls"] == 480
            and data[GROUP]["stress"]["74"]["controls"] == 384
        )
        reserved = {r["seed"] for r in cases if r["group"] == GROUP}
        assert len(reserved) == 120 and reserved.isdisjoint(
            r["seed"] for r in cases if r["group"] != GROUP
        )
        light = read(HERE / "Contraluz.json")["summary"]
        assert light["mixto"]["n"] == sum(
            k["new"] for k in read(HERE / "LuzTemprana.json")["summary"].values()
        )
        safety = all(
            not d[k]["newFP"] for d in data.values() for k in ("main", "stress")
        ) and all(v["73B"] == v["74B"] for v in light.values())

        def beats(t):
            return all(
                t["74"]["valid"] > t[k]["valid"]
                and t["74"]["hit"] > t[k]["hit"]
                and t["74"]["mae"] <= t[k]["mae"]
                for k in ("73B", "73R")
            )

        data["criteria"] = dict(
            policy=sha(FROZEN),
            safety=safety,
            improvedPrimary=beats(data["nuevas"]["main"]),
            improvedFresh=beats(a),
        )
        data["passed"] = safety and beats(a) and beats(data["nuevas"]["main"])
    target = HERE if final else HOME
    save(target / "ResultadosB.json", data)
    write(target / "ComparacionB.csv", [row(r) for r in cases])


if __name__ == "__main__":
    main("--final" in sys.argv)
