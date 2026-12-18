"""Prueba de estrés sobre imágenes decodificadas, anterior a la segmentación y al rastreo."""

from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from unittest.mock import patch

import cv2 as cv
import numpy as np
from banco63 import pool_init
from capas66 import save

from banco71 import HERE, ROOT, TEST
from lector71 import Lector71
from lotes71 import read
from politica71 import checked

CAP = cv.VideoCapture
MODES = ("deriva", "movimiento", "pulso_local")


class Capture:
    def __init__(self, path, mode, start, center):
        self.cap = CAP(path)
        self.mode = mode
        self.start = start
        self.center = center
        self.mask = None

    def __getattr__(self, key):
        return getattr(self.cap, key)

    def read(self):
        ok, im = self.cap.read()
        if not ok:
            return ok, im
        t = self.cap.get(cv.CAP_PROP_POS_MSEC) / 1000 - self.start
        if t <= 2.0:
            return ok, im
        f = min(1.0, max(0.0, (t - 2.0) / 7.5))
        if self.mode == "deriva":
            im[..., 1] = np.clip(im[..., 1].astype("i2") - round(f * 3), 0, 255)
        elif self.mode == "pulso_local" and t > 6.0:
            # Mancha cromática centrada en el pulpejo, sin cambio en el tejido del simulador.
            if self.mask is None:
                h, w = im.shape[:2]
                j, i = np.ogrid[:h, :w]
                a, b = self.center
                r = ((i + 0.5) * 48 / w - 0.5 - a) ** 2 + ((j + 0.5) * 80 / h - 0.5 - b) ** 2
                self.mask = np.exp(-0.5 * r / (3.6**2)).astype("f")
            u = (t - 6.0) / 2.8
            delta = np.rint(3.0 * u**2 * np.exp(2 * (1 - u)) * self.mask).astype("i2")
            im[..., 1] = np.clip(im[..., 1].astype("i2") - delta, 0, 255)
        elif self.mode == "pulso_local":
            pass
        elif self.mode == "movimiento":
            m = np.array([[1, 0, 1.65 * f], [0, 1, -0.85 * f]], "f")
            im = cv.warpAffine(im, m, im.shape[:2][::-1], borderMode=cv.BORDER_REPLICATE)
        else:
            raise ValueError(self.mode)
        return ok, im


@lru_cache
def reader():
    return Lector71()


def simulate(job):
    name, r, mode = job
    actor = reader()
    path = ROOT / name / "clips" / (r["key"] + ".mp4")
    with patch.object(cv, "VideoCapture", lambda path: Capture(path, mode, r["start"], r["xy"][0])):
        row = actor.analizar(path)
    return dict(
        key=r["key"],
        seed=r["seed"],
        mode=mode,
        kind=r["mode"],
        candidate=bool(row.get("trial")),
        pred=bool(row.get("extra")),
        past=bool(row["base"]),
    )


def check():
    checked()
    jobs = []
    for name in TEST:
        for i, r in enumerate(read(ROOT / (name + ".json"))):
            if i // 6 % 5 == 0 and r["T"] is None:
                jobs.extend((name, r, kind) for kind in MODES)
    with ProcessPoolExecutor(4, initializer=pool_init) as pool:
        rows = list(pool.map(simulate, jobs))
    report = {}
    for mode in MODES:
        subset = [v for v in rows if v["mode"] == mode]
        report[mode] = dict(
            controls=len(subset),
            hands=len({v["seed"] for v in subset}),
            eligible=sum(v["candidate"] for v in subset),
            inherited69and70=sum(v["past"] for v in subset),
            proposals=sum(v["pred"] for v in subset),
            newKeys=[v["key"] for v in subset if v["pred"]],
        )
    save(ROOT / "perturbaciones.json", rows)
    save(HERE / "Perturbaciones.json", report)
    print(report)


if __name__ == "__main__":
    check()
