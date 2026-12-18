"""Visor autónomo. Los ejemplos muestran conductas concretas, sin estimar su frecuencia."""

import base64
import json

import cv2 as cv
import numpy as np
import torch
from banco72 import fields
from capas66 import sha
from paquete71 import sensors
from reposo69 import decode
from textura71 import extract

from bancos76 import HERE, HOME, NEW  # isort: skip
from banco74 import series
from base74 import read

from evaluar_b76 import GROUP, additional
from inferir76 import predict
from lector76 import Lector76
from politica_b76 import verify

OUT = HERE.parents[2] / "outputs" / "Capilar-76"


def examples(rows):
    choices = [
        (
            "76B · Cruce con rebote",
            lambda r: r["group"] != GROUP and r["branch"] and r["T"] > 4,
        ),
        (
            "76B · Cruce rápido",
            lambda r: r["group"] != GROUP and r["branch"] and r["T"] < 4,
        ),
        (
            "Comprobación · Error nuevo",
            lambda r: r["group"] == GROUP and r["75C"]["hit"] and not r["76"]["hit"],
        ),
        ("Comprobación · Acierto", lambda r: r["group"] == GROUP and r["76"]["hit"]),
        ("Nueva cifra acertada", lambda r: not r["before"] and r["76"]["hit"]),
        (
            "Corrección del tiempo",
            lambda r: r["before"] and r["76"]["hit"] and not r["75C"]["hit"],
        ),
        ("Lectura con guante", lambda r: r["glove"] and r["76"]["hit"]),
        ("Recuperación rápida", lambda r: r["T"] < 3 and r["76"]["hit"]),
        ("Recuperación lenta", lambda r: r["T"] >= 6 and r["76"]["hit"]),
        ("Un error de tiempo", lambda r: r["76"]["valid"] and not r["76"]["hit"]),
        ("Se abstiene pese al cruce", lambda r: not r["new"] and r["z"]["vote"] > 1),
        ("Falso positivo", lambda r: r["76"]["fp"] and not r["T"]),
    ]
    used = set()
    for title, test in choices:
        for j in range(0, len(rows), 6):
            for pos in (j, j + 2):
                a, b = rows[pos], rows[pos + 1]
                assert a["T"] and a["seed"] == b["seed"] and b["T"] is None
                if a["seed"] in used or not a["d"] or not b["d"]:
                    continue
                if test(b if title == "Falso positivo" else a):
                    used.add(a["seed"])
                    yield title, a, b
                    break
            else:
                continue
            break


def film(reader, r):
    folder = HOME / r["group"] / r["name"]
    seed = r["seed"]
    key = r["key"]
    meta = next(m for m in read(folder / f"{seed}.json") if m["key"] == key)
    p = folder / "clips" / (key + ".mp4")
    assert sha(p) == meta["sha"]
    conf, h, *_ = next(a for a in series(r["name"], seed) if a[0]["key"] == key)
    truth = fields(h, conf, np.arange(-1, 301) / 30)[3][1:]
    o = reader.observar(*decode(p))
    obs = o["obs"]
    raw, xy = extract(p, o["seg"], o["points"], diagnostic=True)
    x = sensors(raw[None], obs["clean"], obs["vis"])
    y, curve = predict(reader.models76, x, trace=True)
    with torch.inference_mode():
        a = torch.from_numpy(x).float()

        def one(m):
            (_, _, local, _, _), (ambient, pure, _) = m.detailed(a)
            return torch.stack([0.3 * local[0, ..., 0], ambient[0], pure[0]])

        site, light, clean = (
            torch.stack([one(m) for m in reader.models76]).median(0).values.numpy()
        )
    d = r["z"]
    assert abs(np.median(np.median(y.reshape(11, 3, -1), 0), 0)[21] - d["t"]) < 0.03
    return dict(
        key=key,
        video=base64.b64encode(p.read_bytes()).decode("ascii"),
        T=meta["T"],
        start=meta["start"],
        offset=r["q"]["start"] - r["start"],
        glove=meta["glove"],
        xy=xy.round(3).tolist(),
        ideal=np.round(100 * (1 - truth), 2).tolist(),
        trace=np.round(100 * (1 - curve[0, :, 0].astype(float)), 2).tolist(),
        before=r["75C"]["seconds"],
        after=r["76"]["seconds"],
        why=r["why"],
        fp=r["76"]["fp"],
        final=r["76B"]["seconds"],
        branch=r["branch"],
        weights=r["route"]["weights"],
        clocks=d["clock"],
        mix=r["route"]["mix"],
        raw=d["t"],
        risk=d["error"],
        trials=d["tests"],
        spatial=np.round(100 * (1 - site), 1).tolist(),
        reference=np.round(light, 2).tolist(),
        signal=np.round(clean, 2).tolist(),
        candidate=r["route"]["t"],
    )


def main():
    torch.set_num_threads(2)
    cv.setNumThreads(1)
    verify()
    rows = [r for g in NEW for r in additional(g) if r["name"] in ("examen", "replica")]
    reader = Lector76()
    pairs = []
    for title, a, b in examples(rows):
        print(title, a["seed"], flush=True)
        pairs.append(
            dict(
                title=title,
                group=a["group"],
                seed=a["seed"],
                films=[film(reader, a), film(reader, b)],
            )
        )
    assert len(pairs) >= 3
    res = read(HERE / "ResultadosB.json")

    data = dict(
        groups={k: res["groups"][k] for k in ("examen76", *NEW)},
        pairs=pairs,
    )
    dst = OUT / "Laboratorio-76.html"
    OUT.mkdir(exist_ok=True, parents=True)
    dst.write_text(
        (HERE / "visor.html")
        .read_text()
        .replace(
            "__DATOS__",
            json.dumps(
                data, allow_nan=False, ensure_ascii=False, separators=(",", ":")
            ).replace("</", "<\\/"),
        )
    )
    print(dst.stat().st_size)


if __name__ == "__main__":
    main()
