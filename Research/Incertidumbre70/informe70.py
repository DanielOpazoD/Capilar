"""Informe autónomo con películas sintéticas incrustadas y curvas del profesor óptico."""

import base64
import csv
import json
import shutil

from banco70 import HERE, OUT, ROOT


def read(p):
    return json.loads(p.read_text())


def examples():
    import numpy as np
    import torch
    from reposo69 import decode

    from lector70 import Lector70

    torch.set_num_threads(2)
    reader = Lector70()

    with (HERE / "Decisiones.csv").open() as f:
        rows = [a for a in csv.DictReader(f) if a["grupo"] in ("examen", "replica")]
    chosen = []
    for label, pred in [
        (
            "Medición añadida",
            lambda v: v["agrega"] == "1" and v["error_s"] and float(v["error_s"]) < 0.50,
        ),
        (
            "Estimación imprecisa",
            lambda v: v["agrega"] == "1" and v["error_s"] and float(v["error_s"]) >= 0.50,
        ),
        ("Detención con cifra", lambda v: v["tipo"] == "gemelo" and v["fp_actual"] == "1"),
        (
            "Cruce después de 9 s",
            lambda v: v["tipo"] == "lento" and float(v["t90_real"]) > 9 and not v["t90_70"],
        ),
        (
            "Luz alternativa",
            lambda v: v["grupo"] == "replica" and v["tipo"] == "lento" and not v["t90_70"],
        ),
    ]:
        for j, v in enumerate(rows):
            i = j - j % 2
            if any(i == k for k, t in chosen):
                continue
            if not all(x["seguimiento"] == "ok" for x in rows[i : i + 2]):
                continue
            if pred(v):
                chosen.append((i, label))
                break
    out = []
    for i, title in chosen:
        group = rows[i]["grupo"]
        j = i if group == "examen" else i - 960
        with np.load(ROOT / (group + "-profesor.npz")) as f:
            paths = f["path"][j : j + 2]
        data = read(ROOT / (group + "-red.json"))[j : j + 2]
        pair = []
        for r, u, target in zip(rows[i : i + 2], data, paths, strict=True):
            assert r["id"] == u["key"]
            video = ROOT / group / "clips" / (r["id"] + ".mp4")
            result = reader.observar(*decode(video))
            frame = result["points"]
            assert abs(result["seg"]["start"] - float(r["retirada_estimada"])) < 1.0e-5
            assert frame["xy"][14:].shape == (38, 13, 2)
            pair.append(
                dict(
                    row=r,
                    xy=np.asarray(frame["xy"][14:], dtype=float).round(2).tolist(),
                    actual=target.round(4).tolist(),
                    pred=[round(z, 4) for z in u["signal"]["trajectory"]],
                    video=base64.b64encode(video.read_bytes()).decode("ascii"),
                )
            )
        out.append(dict(title=title, pair=pair))
    return out


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    payload = {
        k: read(HERE / (k + ".json"))
        for k in ("Resultados", "Margen", "Incertidumbre", "Nube", "Pruebas")
    }
    payload["examples"] = examples()
    html = (
        (HERE / "plantilla.html")
        .read_text()
        .replace("__DATA__", json.dumps(payload, ensure_ascii=False, allow_nan=False))
    )
    (OUT / "Capilar-70.html").write_text(html)
    for p in HERE.iterdir():
        if p.suffix in (".csv", ".md", ".json"):
            shutil.copyfile(p, OUT / p.name)


if __name__ == "__main__":
    main()
