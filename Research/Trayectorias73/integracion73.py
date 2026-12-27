"""Análisis exploratorio posterior al examen. Revisión diferida y control sin acceso al video."""

import csv

import numpy as np
import torch
from capas66 import save

from banco73 import HERE
from evaluar73 import dump
from evaluar_b73 import NEW
from inferir73 import load
from politica_b73 import verify
from relectura73 import read
from reloj73 import records


def summarize(rows):
    result = {}
    for column in ("anterior", "fijo", "redes", "revision"):
        kept = [r for r in rows if r["valida"] and r[column] is not None]
        if kept:
            e = np.array([r[column] - r["referencia"] for r in kept])
            result[column] = dict(
                n=len(e),
                hit=int((abs(e) < 0.5).sum()),
                mae=float(abs(e).mean()),
                bias=float(e.mean()),
                p90=float(np.quantile(abs(e), 0.9)),
            )
        else:
            result[column] = dict(n=0, hit=0, mae=None, bias=None, p90=None)
    # Control de asociación en los videos con cifra previa. La permutación es descriptiva.
    base = [r for r in rows if r["valida"] and r["redes"] is not None]
    if base:
        t = np.array([r["referencia"] for r in base])
        z = np.array([r["redes"] for r in base])
        draw = np.random.default_rng(7378)
        e = np.array([abs(t - draw.permutation(z)).mean() for _ in range(2000)])
        result["shuffledMAE"] = float(np.median(e))
    return result


def main():
    verify()
    torch.set_num_threads(2)
    nets = load()
    cfg = read(HERE / "Confirmacion.json")["results"]
    compare = read(HERE / "Reloj.json")
    with (HERE / "ComparacionB.csv").open() as f:
        full = list(csv.DictReader(f))
    summary = {}
    allrows = []
    for key, banks in (
        ("inicial", ["inicial"]),
        ("segunda", ["segunda"]),
        ("examen", ["examen"]),
        ("confirmacion", NEW),
    ):
        previous = {r["key"]: r for g in banks for r in records(g, nets)}
        rows = []
        for r in full:
            if r["cohorte"] not in banks or r["serie"] == "reto" or not r["t90_73B"]:
                continue
            old = previous.pop(r["id"], None)
            assert bool(old) == bool(r["t90_71"])
            value = old["net"] if old else float(r["t90_73B"])
            rows.append(
                dict(
                    cohorte=key,
                    mano=r["mano"],
                    id=r["id"],
                    anterior=old["old"] if old else None,
                    fijo=7.5 if old else None,
                    redes=old["net"] if old else None,
                    revision=value,
                    referencia=float(r["T90_real"]) if r["T90_real"] else None,
                    valida=int(r["valida_73B"]),
                    fp_conservado=int(r["fp_73B"]),
                    guante=int(r["guante"] == "True"),
                    forma=r["ley"],
                )
            )
        assert not previous
        s = summarize(rows)
        assert s["anterior"]["n"] == compare[key]["valid"]
        assert abs(s["redes"]["mae"] - compare[key]["net"]["mae"]) < 1e-8
        assert s["revision"]["n"] == cfg[key]["combined"]["73"]["valid"]
        assert sum(r["fp_conservado"] for r in rows) == cfg[key]["combined"]["73"]["fp"]
        summary[key] = dict(
            total=s,
            groups={
                k: summarize([r for r in rows if r["valida"] and f(r)])
                for k, f in (
                    ("6–7,5", lambda r: r["referencia"] < 7.5),
                    ("7,5–9,5", lambda r: r["referencia"] >= 7.5),
                    ("con guante", lambda r: r["guante"]),
                    ("sin guante", lambda r: not r["guante"]),
                )
            },
        )
        allrows.extend(rows)
        print(key, s, flush=True)
    save(
        HERE / "Integracion.json",
        dict(retrospective=True, changedDecisions=False, results=summary),
    )
    dump(HERE / "SegundaLectura.csv", allrows)


if __name__ == "__main__":
    main()
