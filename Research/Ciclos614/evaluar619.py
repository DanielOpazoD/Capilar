"""Comparación adicional en familias nuevas, manteniendo el emparejamiento de tomas."""

import csv
import json
import os

import numpy as np
import torch
from evaluar612 import load, paired, verify

import banco619
import swift619
from banco618 import WORK
from camara619 import adjust, fingerprints
from decision617 import read
from evaluar618 import measures

PLAN = {**banco619.PLAN, **swift619.PLAN}
WORLDS = {
    "normal": ("control619", "luz619", "swift619"),
    "adaptada": ("control619", "tono619", "swift619"),
}


def read_bank(k):
    rows, b, _ = load(WORK, k, "612R", plan=PLAN)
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
    for name, d in out.items():
        verify(rows, d)
        if name != "612R":
            np.save(WORK / f"{k}_{name}.npy", d)
    return rows, out


def evaluate():
    groups = {k: read_bank(k) for k in PLAN}
    if [r["id"] for r in groups["luz619"][0]] != [
        r["id"] for r in groups["tono619"][0]
    ]:
        raise ValueError("Escenas sin pareja")
    models = list(groups["luz619"][1])
    for name, keys in WORLDS.items():
        rows = [row for k in keys for row in groups[k][0]]
        m = {
            label: np.concatenate([groups[k][1][label] for k in keys])
            for label in models
        }
        for d in m.values():
            verify(rows, d)
        groups[name] = rows, m
    result = {}
    with (WORK / "Resumen619.csv").open("w", newline="") as f:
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
    with (WORK / "Predicciones619.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["serie", "id", "grupo", "caso", "T90", "tardio", *models])
        for k in PLAN:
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
    (WORK / "Resultados619.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    torch.set_num_threads(3)
    evaluate()
