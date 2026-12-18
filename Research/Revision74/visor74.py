"""Visor sin dependencias de red. Cada ejemplo usa un MP4 generado en el laboratorio."""

import base64
import csv
import json
import sys

import cv2 as cv
import numpy as np
import torch
from banco72 import fields
from capas66 import save, sha
from paquete71 import sensors
from reposo69 import decode
from textura71 import extract

from banco74 import HERE, HOME, series
from base74 import read
from ejemplo74 import example
from gemelos74 import OUT
from inferir74 import predict
from intervencion74 import reader, summarize

TARGET = HERE.parents[2] / "outputs" / "Capilar-74"


def make_video(record, version, title, a, b):
    folder = HOME / record["group"] / record["name"]
    seed = int(record["seed"])
    k = record["key"]
    meta = next(r for r in read(folder / f"{seed}.json") if r["key"] == k)
    p = (folder / "clips" if version == "original" else OUT / version) / (k + ".mp4")
    if version == "original":
        assert sha(p) == meta["sha"]
    else:
        ref = next(r for r in read(OUT / f"{seed}.json") if r["key"] == k)
        assert sha(p) == ref[version]
    dest = HOME / "visor"
    dest.mkdir(exist_ok=True)
    cache = dest / f"{k}-{version}.json"
    if not cache.exists():
        conf, h, *_ = next(
            item for item in series(record["name"], seed) if item[0]["key"] == k
        )
        if version == "rebote":
            conf.update(flare=record["altered"], duration=1.35)
        if version == "debil":
            conf.update(amp=0.64 * conf["amp"])
        sim = fields(h, conf, np.arange(-1, 301) / 30)[3][1:]
        obs = reader().observar(*decode(p))
        raw, xy = extract(p, obs["seg"], obs["points"], diagnostic=True)
        q = obs["obs"]
        x = sensors(raw[None], q["clean"], q["vis"])
        trace = predict(reader().models74, x, trace=True)[1][0, :, 0]
        save(
            cache,
            {
                "truth": meta["T"],
                "start": meta["start"],
                "offset": obs["seg"]["start"] - meta["start"],
                "xy": xy.round(3).tolist(),
                "ideal": np.round((1 - sim) * 100, 3).tolist(),
                "trace": np.round(100 * (1 - trace.astype(float)), 3).tolist(),
                "glove": meta["glove"],
            },
        )
    return dict(
        **read(cache),
        label=title,
        a=float(a) if a else None,
        b=float(b) if b else None,
        video=base64.b64encode(p.read_bytes()).decode("ascii"),
    )


def pair_effect(data, mode, cond, title, message):
    def valid(p):
        return all(p[m]["start"] is not None for m in ("original", mode))

    row = next(p for p in data if valid(p) and cond(p["original"]["t"], p[mode]["t"]))
    labels = (
        ("Original", "Menor contraste")
        if mode == "debil"
        else (
            ("Con rebote", "Sin rebote")
            if row["bounce"]
            else ("Sin rebote", "Con rebote")
        )
    )
    videos = [
        make_video(row, v, lab, row[v]["clock73"], row[v]["t"])
        for lab, v in zip(labels, ("original", mode), strict=True)
    ]
    return {
        "title": title,
        "why": message + " Estas tomas se releyeron sin aportar la decisión de 67.",
        "members": videos,
    }


def ordinary(rows, r, title, msg):
    assert r["T"]
    i = rows.index(r)
    stop = rows[i + 1]
    assert stop["seed"] == r["seed"] and not stop["T"] and stop["case"] == "parada"
    pair = [
        make_video(v, "original", label, v["73R_seconds"], v["74_seconds"])
        for v, label in zip((r, stop), ("Cruce", "Detención"), strict=True)
    ]
    return {"title": title, "why": msg, "members": pair}


def use_examples(pairs, preview):
    out = [example()]
    if not preview:
        with (HERE / "ComparacionB.csv").open() as f:
            rows = [
                r
                for r in csv.DictReader(f)
                if r["group"] in ("mixto", "lento", "confirmacion")
                and r["name"] != "reto"
            ]
        extra = next(
            (r for r in rows if r["why"] == "adicional" and r["74_hit"] == "True"), None
        )
        if extra:
            out.append(
                ordinary(
                    rows,
                    extra,
                    "Una cifra recuperada",
                    "El primer lector se abstuvo. El acuerdo entre tiempo, color y respuesta ante un cambio de iluminación permitió dar una cifra en la primera película.",
                )
            )

        def gain(r):
            return float(r["73R_error"]) - float(r["74_error"])

        confirmed = [
            r for r in rows if r["73R_valid"] == "True" and r["why"] == "revisión"
        ]
        best = max((r for r in confirmed if float(r["73B_seconds"]) < 5.5), key=gain)
        out.append(
            ordinary(
                rows,
                best,
                "Corregir un reloj corto",
                "El primer reloj marcaba menos de 5,5 s. El análisis de la trayectoria completa cambió el tiempo al cierre. A la derecha, la mano de control comparte la escena y se detiene antes del 90 %.",
            )
        )
    out.extend(
        [
            pair_effect(
                pairs,
                "rebote",
                lambda a, b: a and b,
                "El color cambia después del cruce",
                "El simulador cambia el color únicamente después de llegar al 90 %. Ambas lecturas dan cifra. Compara cuánto se desplaza el reloj.",
            ),
            pair_effect(
                pairs,
                "rebote",
                lambda a, b: bool(a) != bool(b),
                "El rebote cambia la decisión",
                "Solo una de las tomas da cifra. El color posterior todavía puede cambiar la decisión aunque la curva anterior al T90 sea idéntica.",
            ),
            pair_effect(
                pairs,
                "debil",
                lambda a, b: a and not b,
                "El mismo tiempo con señal débil",
                "La amplitud inicial cae al 64 %. Las curvas normalizadas del simulador coinciden. Cambia a las redes de 74 para ver las diferencias de reconstrucción.",
            ),
        ]
    )
    if not preview:
        worst = min(confirmed, key=gain)
        out.append(
            ordinary(
                rows,
                worst,
                "Una corrección que empeora",
                "En esta mano el tiempo inicial era mejor que la revisión de 74. La precisión media no garantiza una mejora en cada película.",
            )
        )
    return out


def main(preview):
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    if preview:
        g = read(HOME / "ResultadosB.json")["historico"]
        results = {"nuevas": g, "mixto": g, "passed": False}
        extra = "Prueba interna"
    else:
        results = read(HERE / "ResultadosB.json")
        d = read(HERE / "Contraluz.json")["summary"]["confirmacion"]
        extra = f"En el primer desafío de 192 intervenciones tempranas hubo un falso heredado y uno nuevo de 74A. 74B rechazó el nuevo. En la confirmación se hicieron {d['n']} pruebas tempranas en 120 manos distintas, {d['effective']} con cambios en los píxeles. Hubo {d['73B']} falsos con 73B, {d['74A']} con 74A y {d['74B']} con 74B."
    pairs = read(HERE / "IntervencionB.json")["pairs"]
    cases = use_examples(pairs, preview)
    groups = {}
    for k, v in results.items():
        if k not in (
            "nuevas",
            "confirmacion",
            "mixto",
            "lento",
            "anteriores",
            "historico",
            "desarrollo",
        ):
            continue
        groups[k] = {
            "main": v["main"],
            "stress": v["stress"],
            "seen": v["seen"],
            "detail": {
                b: v["detail"][b]
                for b in ("under3", "from3", "from55", "from6", "from75")
            },
        }
    data = {
        "groups": groups,
        "extra": extra,
        "passed": results["passed"],
        "cases": cases,
        "pairs": {k: summarize(pairs, k) for k in ("rebote", "debil")},
    }
    html = (HERE / "visor.html").read_text()
    assert html.count("/*DATOS*/") == 1
    document = html.replace(
        "/*DATOS*/",
        json.dumps(
            data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).replace("</", "<\\/"),
    )
    root = HOME if preview else TARGET
    root.mkdir(parents=True, exist_ok=True)
    file = root / "Capilar-74.html"
    file.write_text(document)
    print(len(cases), file.stat().st_size)


if __name__ == "__main__":
    main("--previa" in sys.argv)
