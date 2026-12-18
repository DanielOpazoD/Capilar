"""Reproducir sobre los cuadros del MP4 los engaños ópticos tempranos de 74."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import cv2 as cv
import numpy as np
from capas66 import save, sha
from paquete71 import sensors
from textura71 import extract

from bancos75 import HOME, NEW  # isort: skip
from banco74 import HOME as OLD
from banco74 import TEST
from base74 import read
from controles_b74 import model
from luz_temprana74 import Early
from politica_b74 import FROZEN, verify

ROOT = HOME / "temprana"


def tasks():
    for g, (seed, n) in {
        "ajuste": (3230001, 80),
        "mixto": (3240001, 48),
        "confirmacion": (3260001, 60),
        **NEW,
    }.items():
        for i, name in enumerate(TEST):
            for j in range(n):
                key = seed + i * 1000 + j * (3 if g == "mixto" else 1)
                for mode in ("pulso", "cromatica"):
                    yield g, name, key, mode


def sample(z, p):
    if not z["profile74"]:
        return None
    obs = z["obs"]
    x = sensors(extract(p, z["seg"], z["points"])[None], obs["clean"], obs["vis"])[
        0
    ].astype("e")
    assert x.shape == (38, 13, 24) and np.isfinite(x).all()
    return x


def run(args):
    group, name, seed, mode = args
    dst = ROOT / f"{seed}-{mode}.json"
    if dst.exists():
        assert read(dst)["policy"] == sha(FROZEN)
        return
    root = (HOME if group in NEW else OLD) / group / name
    r = read(root / f"{seed}.json")[1]
    p = root / "clips" / (r["key"] + ".mp4")
    assert r["T"] is None and r["case"] == "parada" and sha(p) == r["sha"]
    streams = []

    def make(path):
        obj = Early(path, mode, r)
        streams.append(obj)
        return obj

    reader = model()
    with patch.object(cv, "VideoCapture", make):
        z = reader.analizar(p)
        x = sample(z, p)
    if x is not None:
        np.save(dst.with_suffix(".npy"), x, allow_pickle=False)
    record = dict(
        group=group,
        name="temprana",
        seed=seed,
        key=r["key"] + "-" + mode,
        T=None,
        case=r["case"],
        mode=mode,
        start=r["start"],
        glove=r["glove"],
        frames=max(s.changed for s in streams),
        event=z["event"],
        first74=bool(z["first74"]),
        q=z["quality74"],
        x=z["profile74"],
        policy=sha(FROZEN),
    )
    save(dst, record)


if __name__ == "__main__":
    verify()
    ROOT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv("WORKERS", "4"))) as pool:
        for i, _ in enumerate(
            pool.map(
                run, (a for a in tasks() if not sys.argv[1:] or a[0] in sys.argv[1:])
            ),
            1,
        ):
            if i % 24 == 0:
                print(i, flush=True)
