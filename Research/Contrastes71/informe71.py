"""Laboratorio local autocontenido con los puntos y vídeos efectivamente analizados."""

import base64
import csv
import json
import shutil

import numpy as np
import torch

from banco71 import HERE, OUT, ROOT
from lotes71 import read
from registro71 import follow


def examples():
    torch.set_num_threads(1)
    with (HERE / "Decisiones.csv").open() as f:
        rows = [v for v in csv.DictReader(f) if v["grupo"] in ("examen", "replica")]
    clips = []
    used = set()
    for title, accept in [
        (
            "Acierto adicional",
            lambda r: r["agrega"] == "1" and r["error_s"] and float(r["error_s"]) < 0.5,
        ),
        (
            "Cifra adicional imprecisa",
            lambda r: r["agrega"] == "1" and r["error_s"] and float(r["error_s"]) >= 0.5,
        ),
        ("Detención con cifra falsa", lambda r: r["tipo"] == "parada" and r["fp_actual"] == "1"),
        ("Rebote de color", lambda r: r["modo"] == "rebote"),
        ("Cruce sin retorno completo", lambda r: r["modo"] == "residual"),
        (
            "Cruce después de 9 s",
            lambda r: r["modo"] == "completa" and float(r["t90_real"]) >= 9 and not r["t90_71"],
        ),
        ("Cámara alternativa", lambda r: r["grupo"] == "replica" and r["modo"] == "completa"),
    ]:
        for i, row in enumerate(rows):
            if i % 6 >= 4 or row["mano"] in used or not accept(row):
                continue
            j = i - i % 2
            pair = rows[j : j + 2]
            if not all(v["estado"] == "ok" for v in pair):
                continue
            name = row["grupo"]
            k = j if name == "examen" else j - 960
            preds = read(ROOT / (name + "-red.json"))[k : k + 2]
            with np.load(ROOT / (name + "-objetivo.npz"), allow_pickle=False) as f:
                ideal = f["truth"][k : k + 2, :, 13]
            movies = []
            for r, y, a in zip(pair, ideal, preds, strict=True):
                assert r["id"] == a["key"]
                path = ROOT / name / "clips" / (r["id"] + ".mp4")
                seg, spot, xy, raw = follow(path)
                assert abs(seg["start"] - float(r["retirada_estimada"])) < 1.0e-5
                q = a["trial"]
                movies.append(
                    dict(
                        row=r,
                        xy=xy.round(3).tolist(),
                        quality=raw[..., 15].round(2).tolist(),
                        video=base64.b64encode(path.read_bytes()).decode("ascii"),
                        truth=y.round(5).tolist(),
                        deficit=q["deficit"],
                        observed=q["measured"],
                        camera=q["camera"],
                        alt=q["alternatives"],
                    )
                )
            clips.append(dict(title=title, pair=movies, index=i % 2))
            used.add(row["mano"])
            break
    assert len(clips) >= 4
    return clips


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    reports = {
        k: read(HERE / (k + ".json"))
        for k in (
            "Resultados",
            "Nube",
            "Perturbaciones",
            "Registro",
            "Contrafactuales",
            "Incertidumbre",
            "Sensibilidad",
            "Trasplante",
            "Ambiguos",
        )
    }
    cases = ROOT / "ejemplos.json"
    if not cases.exists():
        cases.write_text(json.dumps(examples(), allow_nan=False))
    reports["clips"] = read(cases)
    page = (
        (HERE / "plantilla.html")
        .read_text()
        .replace("__DATA__", json.dumps(reports, ensure_ascii=False, allow_nan=False))
    )
    (OUT / "Capilar-71.html").write_text(page)
    for p in HERE.iterdir():
        if p.suffix in (".csv", ".md", ".json"):
            shutil.copyfile(p, OUT / p.name)


if __name__ == "__main__":
    build()
