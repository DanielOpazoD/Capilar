"""Volver al MP4 y retirar solo el rebote simulado conservando el mismo T90. Sin recalibrar."""

import csv
import sys

import cv2 as cv
import numpy as np
import torch
from banco68 import Shade
from banco69 import paint
from capas66 import save, sha

from banco72 import HERE, ROOT, fields, series
from lector_b72 import LectorB72
from lotes72 import read


def experiment(which):
    folder = ROOT if which == "regresion" else ROOT / "confirmacion"
    with (HERE / f"B-{which}.csv").open() as f:
        records = list(csv.DictReader(f))
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    reader = LectorB72()
    results = []
    home = folder / "sin-rebote"
    home.mkdir(exist_ok=True)
    for i, item in enumerate(records):
        if item["T90_71"] or not item["T90_72A"]:
            continue
        j = i % 6
        seed = int(item["mano"])
        name = item["serie"]
        meta = read(folder / name / f"{seed}.json")[j]
        actual = folder / name / "clips" / (item["id"] + ".mp4")
        assert sha(actual) == meta["sha"] and meta["key"] == item["id"]
        out = reader.analizar(actual)
        assert out["acceptedA"] and bool(out["extra"]) == bool(item["T90_72B"])
        dt = abs(out["acceptedA"]["t90"] - float(item["T90_72A"]))
        assert dt < 1 / 30
        # Distinguir sensibilidad numérica al rastreo de un cambio efectivo de decisión.
        rec = dict(
            key=item["id"],
            mode=item["modo"],
            start=meta["start"],
            truth=meta["T"],
            veto=out["reasonB"],
            spectralA=out["acceptedA"]["t90"],
            spectralB=bool(out["extra"]),
            difference=dt,
        )
        if meta["mode"] == "rebote":
            r, h, _, _ = list(series(name, seed))[j]
            assert r["key"] == item["id"] and r["flare"] > 0
            h.baseMaps = {}
            fixed = dict(r, flare=0.0)
            assert r["goal"] == fixed["goal"] == meta["T"]
            t = np.arange(-1, 301) / 30
            before = fields(h, r, t)[3]
            after = fields(h, fixed, t)[3]
            assert np.array_equal(before[t <= r["goal"]], after[t <= r["goal"]])
            assert np.any(after > before)
            camera = Shade(fixed, h)
            camera.refine = True
            paint(h, fixed, home, camera, fields)
            altered = reader.analizar(home / (r["key"] + ".mp4"))
            rec.update(
                removed=True,
                retainedA=bool(altered.get("acceptedA")),
                retainedB=bool(altered.get("extra")),
                anyEvent=bool(altered["event"]),
                after=altered.get("reasonB"),
            )
        results.append(rec)
        print(len(results), rec["mode"], rec["veto"], rec.get("after"), flush=True)
    save(HERE / ("Relectura-" + which + ".json"), results)


if __name__ == "__main__":
    experiment(sys.argv[1])
