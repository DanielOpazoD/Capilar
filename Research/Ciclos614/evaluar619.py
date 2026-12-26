"""Comparación adicional en familias nuevas, manteniendo el emparejamiento de tomas."""

import argparse
import csv
import json
import os

import numpy as np
import torch
from evaluar612 import load, paired, verify

import banco619
import banco621
import swift619
import swift621
from banco618 import WORK
from camara619 import adjust, fingerprints, partial
from decision617 import read
from decision621 import restrict
from evaluar618 import measures

PLAN = {**banco619.PLAN, **swift619.PLAN}
WORLDS = {
    "normal": ("control619", "luz619", "swift619"),
    "adaptada": ("control619", "tono619", "swift619"),
}


PLAN620 = {**banco619.PLAN620, **swift619.PLAN620}


PLAN621 = {**banco621.PLAN, **swift621.PLAN}


def read_bank(k, plan=PLAN):
    rows, b, _ = load(WORK, k, "612R", plan=plan)
    with np.load(WORK / f"{k}_607.npz") as f:
        t, s, v = f["t"], f["score"], f["valid"]
    with np.load(WORK / f"{k}_indicadores.npz") as f:
        old = dict(f)
    with np.load(WORK / f"{k}_616.npz") as f:
        new = dict(f)
    out = {"612R": b}
    for name in ["617S", "617T", "618"]:
        out[name] = read(t, s, v, old, new, name)
    ds = []
    for file in sorted((WORK / k).glob("raw*.npz")):
        with np.load(file) as f:
            z, q, pos = (f[j] for j in ("z", "q", "pos"))
        for i in range(0, len(z), 192):
            sel = slice(i, i + 192)
            ds.append(
                fingerprints(
                    z[sel], q[sel], pos[sel], os.environ.get("CAPILAR_616", "cpu")
                )
            )
    x = np.concatenate(ds)
    np.testing.assert_allclose(x[:, 0], new["t"], atol=0.0002, rtol=0)
    for name in ("619", "619B"):
        out[name] = adjust(out["618"], x, broad=name == "619B")
        if np.any(np.isfinite(out[name]) & ~np.isfinite(out["618"])):
            raise ValueError("Corrección indebida de una abstención")
    if k in PLAN620 or k in PLAN621:
        out["620"] = partial(out["618"], x)
        if np.any(np.isfinite(out["620"]) & ~np.isfinite(out["618"])):
            raise ValueError("Rescate no permitido en 620")
    if k in PLAN621:
        for mode in ("621", "621S"):
            out[mode] = restrict(b, out["620"], old, new, mode)
    for name, d in out.items():
        verify(rows, d)
        if name != "612R":
            np.save(WORK / f"{k}_{name}.npy", d)
    return rows, out


def evaluate(cycle="619"):
    plan = {"619": PLAN, "620": PLAN620, "621": PLAN621}[cycle]
    key_l, key_t = "luz" + cycle, "tono" + cycle
    groups = {k: read_bank(k, plan) for k in plan}
    if [r["id"] for r in groups[key_l][0]] != [r["id"] for r in groups[key_t][0]]:
        raise ValueError("Escenas sin pareja")
    models = list(groups[key_l][1])
    for name, labels in WORLDS.items():
        keys = [label.replace("619", cycle) for label in labels]
        rows = [row for k in keys for row in groups[k][0]]
        m = {
            label: np.concatenate([groups[k][1][label] for k in keys])
            for label in models
        }
        for d in m.values():
            verify(rows, d)
        groups[name] = rows, m
    result = {}
    with (WORK / f"Resumen{cycle}.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "serie",
                "modelo",
                "llegadas",
                "cifras",
                "aciertos",
                "cobertura_pct",
                "mae_s",
                "sesgo_s",
                "controles",
                "fp",
                "fp_nuevos_612R",
                "tardios",
                "anticipa",
                "anticipa_nueva_612R",
                "U2",
            ]
        )
        for name, (rows, m) in groups.items():
            stat = {key: measures(rows, d, m["612R"]) for key, d in m.items()}
            result[name] = {
                "modelos": stat,
                "cambio619": measures(rows, m["619"], m["618"], "618"),
                "diferencia619": paired(rows, m["619"], m["618"]),
                "diferencia618": paired(rows, m["618"], m["612R"]),
            }
            if cycle == "620":
                result[name].update(
                    cambio620=measures(rows, m["620"], m["618"], "618"),
                    diferencia620=paired(rows, m["620"], m["618"]),
                    contra612R=paired(rows, m["620"], m["612R"]),
                )
            if cycle == "621":
                for mode in ("621", "621S"):
                    result[name][mode + "vs617S"] = measures(
                        rows, m[mode], m["617S"], "617S"
                    )
                    result[name][mode + "cambio"] = paired(rows, m[mode], m["617S"])
                    result[name][mode + "vs612R"] = paired(rows, m[mode], m["612R"])
            for key, r in stat.items():
                a = r["tramos"]["todas"]
                record = [
                    name,
                    key,
                    *[
                        a[k]
                        for k in [
                            "n",
                            "cifras",
                            "estricto",
                            "cobertura",
                            "mae",
                            "sesgo",
                        ]
                    ],
                    *[
                        r[k]
                        for k in [
                            "controles",
                            "fp",
                            "fpNuevo",
                            "tardios",
                            "anticipa",
                            "anticipaNueva",
                            "u2",
                        ]
                    ],
                ]
                w.writerow(record)
                print(
                    *[round(x, 4) if type(x) is float else x for x in record],
                    flush=True,
                )
    with (WORK / f"Predicciones{cycle}.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["serie", "id", "grupo", "caso", "T90", "tardio", *models])
        for k in plan:
            rows, m = groups[k]
            for i, row in enumerate(rows):
                w.writerow(
                    [
                        k,
                        *[row[j] for j in ("id", "grupo", "caso", "verdad", "tardio")],
                        *[
                            float(d[i]) if np.isfinite(d[i]) else None
                            for d in m.values()
                        ],
                    ]
                )
    (WORK / f"Resultados{cycle}.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    torch.set_num_threads(3)
    cli = argparse.ArgumentParser()
    cli.add_argument("--ciclo", choices=("619", "620", "621"), default="619")
    evaluate(cli.parse_args().ciclo)
