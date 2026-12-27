"""Confirmar en el MP4 el único nuevo tiempo de 75B en la cohorte adicional."""

import base64

import cv2 as cv
import torch
from capas66 import save, sha

from bancos75 import HERE, HOME  # isort: skip
from base74 import read

from lector_c75 import LectorC75
from politica_c75 import FROZEN


def review():
    candidates = [
        v
        for v in read(HERE / "ResultadosC.json")["affected"]
        if v["group"] == "extra75"
    ]
    assert len(candidates) == 1
    v = candidates[0]
    a = read(HOME / "series" / (v["group"] + "-" + v["name"] + ".json"))
    r = next(z for z in a if z["key"] == v["key"])
    folder = HOME / v["group"] / v["name"]
    path = folder / "clips" / (r["key"] + ".mp4")
    m = next(
        z for z in read(folder / (str(r["seed"]) + ".json")) if z["key"] == v["key"]
    )
    assert sha(path) == m["sha"]
    reader = LectorC75()
    z = reader.analizar(path, previo=r["first"])
    assert (
        not reader.enabled
        and not z["previous74"]
        and z["secondary75"]
        and not z["event"]
    )
    assert abs(z["secondary75"]["t90"] - v["t"]) < 1 / 30 and len(z["inverse"]) == 6
    diff = max(
        abs(d["t"] - y["t"]) for d, y in zip(z["inverse"], v["trials"], strict=True)
    )
    assert diff < 1 / 30
    data = dict(
        policy=sha(FROZEN),
        seed=r["seed"],
        key=v["key"],
        start=m["start"],
        T=m["T"],
        reading=v["t"],
        tests=[a["t"] for a in v["trials"]],
        difference=diff,
        sha=sha(path),
        kept=bool(z["event"]),
    )
    save(HERE / "Ejemplo.json", data)
    return data


def attachment():
    d = read(HERE / "Ejemplo.json")
    p = HOME / "extra75" / "examen" / "clips" / (d["key"] + ".mp4")
    assert sha(p) == d["sha"]
    return dict(d, video=base64.b64encode(p.read_bytes()).decode("ascii"))


if __name__ == "__main__":
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    print(review())
