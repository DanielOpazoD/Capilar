"""Repetir decisiones sobre clips individuales y modificar solo el rebote, si existe."""

import csv
import json
import sys

import cv2 as cv
import numpy as np
import torch
from banco68 import Shade
from banco69 import paint
from banco72 import fields, series
from capas66 import save, sha

from banco73 import HERE, ROOT
from evaluar_b73 import BANKS, NEW
from lector_b73 import LectorB73


def read(p):
    return json.loads(p.read_text())


def source(r):
    name = r["serie"]
    seed = int(r["mano"])
    home = BANKS[r["cohorte"]][0] / name
    meta = read(home / f"{seed}.json")
    j = next(i for i, v in enumerate(meta) if v["key"] == r["id"])
    path = home / "clips" / (r["id"] + ".mp4")
    assert sha(path) == meta[j]["sha"]
    return path, meta[j], j


def replay(reader, row):
    path, r, j = source(row)
    out = reader.analizar(path)
    assert not out["base"]
    delta = {}
    for tag, key in (("73", "extraA"), ("73B", "extra")):
        t = row["t90_" + tag]
        assert bool(out[key]) == bool(t), (r["key"], key, t, out[key])
        if t:
            delta[tag] = abs(out[key]["t90"] - float(t))
            assert delta[tag] < 1 / 30
    info = dict(
        key=r["key"],
        case=r["mode"],
        group=row["cohorte"],
        T=r["T"],
        time73=row["t90_73"],
        timeB=row["t90_73B"],
        difference=delta,
        reasonB=out["reasonB"],
    )
    if r["mode"] == "rebote":
        conf, h, _, _ = list(series(row["serie"], r["seed"]))[j]
        assert conf["key"] == r["key"] and conf["flare"] > 0
        h.baseMaps = {}
        fixed = dict(conf, flare=0.0)
        t = np.arange(-1, 301) / 30.0
        d, e = [fields(h, a, t)[3] for a in [conf, fixed]]
        assert np.array_equal(d[t <= r["T"]], e[t <= r["T"]]) and (e > d).any()
        cam = Shade(fixed, h)
        cam.refine = True
        folder = ROOT / "sin-rebote"
        folder.mkdir(exist_ok=True)
        paint(h, fixed, folder, cam, fields)
        v = reader.analizar(folder / path.name)
        info["withoutBounce"] = dict(
            retained=bool(v["extra"]),
            event=bool(v["event"]),
            why=v["reasonB"],
            t90=v["event"]["t90"] if v["event"] else None,
        )
    print(info, flush=True)
    return info


def main(partial):
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    path = (ROOT if partial else HERE) / "ComparacionB.csv"
    with path.open() as f:
        rows = list(csv.DictReader(f))
    prior = ROOT / "parcial-replay.json"
    info = {} if partial or not prior.exists() else {v["key"]: v for v in read(prior)}
    reader = LectorB73()
    token = {"t90": 1.2}
    assert reader.medir(None, None, previo=token) is token
    assert reader.medir(None, None, previo=None) is None and not reader.enabled
    for r in rows:
        if (
            r["cohorte"] not in (*NEW, "examen", "inicial", "segunda")
            or r["serie"] == "reto"
            or r["t90_71"]
            or not (r["t90_73"] or r["t90_73B"])
        ):
            continue
        if r["id"] not in info:
            info[r["id"]] = replay(reader, r)
        assert info[r["id"]]["timeB"] == r["t90_73B"]
    save(prior if partial else HERE / "Relectura.json", list(info.values()))


if __name__ == "__main__":
    main("--previa" in sys.argv)
