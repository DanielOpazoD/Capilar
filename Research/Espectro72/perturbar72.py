"""Negativos ópticos antes de la detección de la retirada. Solo el generador accede a la geometría real."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from unittest.mock import patch

import banco71
import cv2 as cv
import numpy as np
from banco63 import pool_init
from capas66 import save
from controles71 import MODES, Capture
from historico71 import source
from lector71 import Lector71
from lotes71 import read, table
from paquete71 import sensors
from seleccion71 import DEV, SAFETY
from textura71 import extract

from banco72 import ROOT, TEST

KINDS = (*MODES, "imitacion")


class Lighting(Capture):
    def __init__(self, path, mode, r):
        super().__init__(path, mode, r["start"], r["xy"][0])
        self.rest = []
        self.early = []
        self.pre = r.get("pre", self.start - r.get("pressure", 1) - 0.46)

    def read(self):
        if self.mode != "imitacion":
            return super().read()
        ok, im = self.cap.read()
        if not ok:
            return ok, im
        now = self.cap.get(cv.CAP_PROP_POS_MSEC) / 1000
        t = now - self.start
        if self.mask is None:
            h, w = im.shape[:2]
            j, i = np.ogrid[:h, :w]
            a, b = self.center
            r = ((i + 0.5) * 48 / w - 0.5 - a) ** 2 + ((j + 0.5) * 80 / h - 0.5 - b) ** 2
            self.mask = np.exp(-0.5 * r / 3.6**2).astype("f")
            self.inside = r < 2.8**2
        if now < self.pre or 0.6 < t < 1.45:
            (self.rest if now < self.pre else self.early).append(im[self.inside].mean(0))
        if t > 5.9:
            if not hasattr(self, "vector"):
                assert self.early and self.rest
                shift = np.median(self.early, 0) - np.median(self.rest, 0)
                self.vector = np.clip(shift, -26, 26).astype("f")
            a = min(1, (t - 5.9) / 3.1)
            # Cámara local colineal al cambio de la mano, hasta 12 % de su contraste inicial.
            delta = np.rint(self.mask[..., None] * self.vector * (0.12 * a * a * (3 - 2 * a))).astype(
                "i2"
            )
            im = np.clip(im.astype("i2") - delta, 0, 255).astype("uint8")
        return ok, im


@lru_cache
def reader():
    return Lector71()


def work(job):
    home, r, mode, group = job
    path = home / "clips" / (r["key"] + ".mp4")
    key = mode + "-" + r["key"]
    dest = ROOT / group
    out = dest / (key + ".json")
    if out.exists():
        return
    actor = reader()
    with patch.object(cv, "VideoCapture", lambda path: Lighting(path, mode, r)):
        row = actor.analizar(path)
        z = dict(key=key, seed=r["seed"], mode=mode, case=r["case"], old=row["event"], trial=None)
        if row.get("trial"):
            obs = row["obs"]
            x = sensors(extract(path, row["seg"], row["points"])[None], obs["clean"], obs["vis"])
            np.save(dest / (key + ".npy"), x[0], allow_pickle=False)
            z.update(reference=row["vote"], signal=row["signal"], trial=row["trial"])
    save(out, z)


def tasks(group):
    if group == "reto":
        for name in TEST:
            for i, r in enumerate(read(ROOT / (name + ".json"))):
                if i // 6 % 5 == 0 and r["T"] is None:
                    for mode in KINDS:
                        yield ROOT / name, r, mode, group
    elif group == "estres":
        ids = {r["key"] for r in read(banco71.ROOT / "adversos.json")}
        assert len(ids) == 84
        for name in DEV + SAFETY:
            root = source(name[5:])[0] if name.startswith("prev-") else banco71.ROOT / name
            for r, *_ in table(name):
                if r["key"] in ids:
                    assert r["T"] is None
                    for mode in KINDS:
                        yield root, r, mode, group
    else:
        raise ValueError(group)


if __name__ == "__main__":
    group = sys.argv[1]
    (ROOT / group).mkdir(exist_ok=True)
    jobs = list(tasks(group))
    assert len(jobs) == (336 if group == "estres" else 1024)
    with ProcessPoolExecutor(int(os.getenv("NCPU", "5")), initializer=pool_init) as pool:
        for i, _ in enumerate(pool.map(work, jobs)):
            if i % 48 == 47:
                print(group, i + 1, flush=True)
