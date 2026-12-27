"""Comparar la fusión con 609 y 654 en exposiciones generales.

La unidad del intervalo es la familia. Primero se agregan sus escenarios,
sus exposiciones o ambos. El programa nunca ajusta pesos ni decide el T90.
"""

import argparse
import csv
import os

import numpy as np
import optica659 as opt

import banco660 as b
import color660 as c
import entrenar660 as fit

STAGES = {"desarrollo": fit.CALIBRATION, "664": tuple(b.EXAM), "665": tuple(b.CONFIRM)}
METRICS = ("maeSitio", "maeMedia", "maeEspacial")
READERS = ("609", "654", "660")


def prepare(stage):
    # Regenera las referencias a partir de semillas, sin consultar predicciones.
    for split in STAGES[stage]:
        ids, _, _ = fit.reference(split)
        print(split, len(ids), "referencias", flush=True)


def group(bank, device, cache):
    scores = []
    weights = []
    for args, target in fit.supervised(bank, device, cache):
        out, w, _ = c.combine(*args)
        metrics = np.stack(
            [opt.errors(m, target)[:, :, :3] for m in (args[0], args[1], out)], axis=1
        )
        scores.append(metrics)
        weights.append(w)
    x = np.concatenate(scores).reshape(-1, 8, len(READERS), len(opt.WINDOWS), 3)
    w = np.concatenate(weights).reshape(-1, 8)
    print(bank, len(x), "familias", flush=True)
    return x, w


def summarize(stage, camera, x, w):
    # x[familia,escena,método,ventana,métrica]
    n = len(x)
    if n < 2 or x.shape != (n, 8, 3, len(opt.WINDOWS), 3) or w.shape != (n, 8):
        raise ValueError("Comparación incompleta")
    for i, case in enumerate((*opt.CASES, "todas")):
        selected = x[:, i] if i < 8 else x.mean(axis=1)
        weights = w[:, i] if i < 8 else w.mean(axis=1)
        for k, window in enumerate(opt.WINDOWS):
            row = {
                "etapa": stage,
                "camara": camera,
                "origen": "general",
                "caso": case,
                "ventanaS": window,
                "familias": n,
                "peso654": float(weights.mean()),
            }
            data = selected[:, :, k]
            for j, name in enumerate(METRICS):
                for m, reader in enumerate(READERS):
                    row[name + reader] = data[:, m, j].mean()
                for r, reference in enumerate(READERS[:2]):
                    delta = data[:, 2, j] - data[:, r, j]
                    value = delta.mean()
                    radius = 1.959963984540054 * delta.std(ddof=1) / np.sqrt(n)
                    key = "delta" + name[3:] + reference
                    row[key] = value
                    row[key + "Inf95"] = value - radius
                    row[key + "Sup95"] = value + radius
            yield row


def collect(stage, device, cache):
    replicas = []
    for key in b.CAMERAS:
        collected = [group(split + key, device, cache) for split in STAGES[stage]]
        replicas.append(
            tuple(np.concatenate(rows) for rows in zip(*collected, strict=True))
        )
    return replicas


def export(stage, replicas):
    table = []
    if len(replicas) != len(b.CAMERAS):
        raise ValueError("Faltan condiciones")
    for camera, (scores, w) in zip(b.CAMERAS, replicas, strict=True):
        table.extend(summarize(stage, camera, scores, w))
    combined = tuple(np.mean(v, axis=0) for v in zip(*replicas, strict=True))
    table.extend(summarize(stage, "conjunto", *combined))
    dest = b.WORK / f"Color{stage}.csv"
    tmp = dest.with_suffix(".tmp.csv")
    with tmp.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    tmp.replace(dest)
    print(dest, flush=True)
    for row in table:
        if row["camara"] == "conjunto" and row["ventanaS"] == "0-10":
            print(
                row["caso"],
                *(round(row["maeSitio" + k], 6) for k in READERS),
                round(row["peso654"], 4),
            )


def run(stages, device, cache=False):
    results = []
    for stage in stages:
        if stage != "desarrollo" and not (b.WORK / f"Decision{stage}.json").is_file():
            raise ValueError("Cerrar las decisiones antes de comparar el color")
        replicas = collect(stage, device, cache)
        export(stage, replicas)
        results.append(replicas)
    if tuple(stages) == ("664", "665"):
        merged = [
            tuple(np.concatenate(q) for q in zip(a, z, strict=True))
            for a, z in zip(*results, strict=True)
        ]
        export("664y665", merged)


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("etapas", nargs="+", choices=STAGES)
    cli.add_argument("--preparar", action="store_true")
    cli.add_argument("--cache-dev", action="store_true")
    cli.add_argument("--device", default=os.getenv("CAPILAR_654", "cpu"))
    a = cli.parse_args()
    if a.preparar:
        for stage in a.etapas:
            prepare(stage)
    else:
        run(a.etapas, a.device, a.cache_dev)
