"""Prueba adicional de seguridad sobre las detenciones rápidas. Nunca selecciona el modelo."""

import os
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import cv2 as cv
import numpy as np
from capas66 import save, sha
from controles71 import Capture

from banco74 import HERE, HOME, TEST
from base74 import read
from intervencion74 import reader
from politica74 import check

ROOT = HOME / "temprana"


class Early(Capture):
    def __init__(self, path, mode, r):
        super().__init__(path, mode, r["start"], r["xy"][0])
        self.pre = r["pre"]
        self.reference = []
        self.first = []
        self.changed = 0

    def read(self):
        ok, im = self.cap.read()
        if not ok:
            return ok, im
        now = self.cap.get(cv.CAP_PROP_POS_MSEC) / 1000
        t = now - self.start
        if self.mask is None:
            h, w = im.shape[:2]
            j, i = np.ogrid[:h, :w]
            x, y = self.center
            rad = ((i + 0.5) * 48 / w - 0.5 - x) ** 2 + (
                (j + 0.5) * 80 / h - 0.5 - y
            ) ** 2
            self.mask = np.exp(-0.5 * rad / (3.6**2)).astype("f")
            self.core = rad < 2.8**2
        if now < self.pre:
            self.reference.append(im[self.core].mean(0))
        if 0.48 < t < 0.98:
            self.first.append(im[self.core].mean(0))
        if t > 1.05:
            if not hasattr(self, "direction"):
                shift = np.median(self.first, 0) - np.median(self.reference, 0)
                self.direction = np.clip(shift, -26, 26).astype("f")
            u = (t - 1.05) / 1.65
            if self.mode == "pulso":
                vector = np.array([0, 3 * u * u * np.exp(2 * (1 - u)), 0], "f")
            else:
                u = min(u, 1)
                vector = self.direction * 0.12 * u * u * (3 - 2 * u)
            delta = np.rint(self.mask[..., None] * vector).astype("i2")
            if np.any(delta):
                self.changed += 1
                im = np.clip(im.astype("i2") - delta, 0, 255).astype("uint8")
        return ok, im


def job(args):
    root, r, mode = args
    key = r["key"]
    p = root / "clips" / (key + ".mp4")
    assert not r["T"] and r["case"] == "parada" and sha(p) == r["sha"]
    out = ROOT / (mode + "-" + key + ".json")
    if not out.exists():
        streams = []

        def make(path):
            x = Early(path, mode, r)
            streams.append(x)
            return x

        with patch.object(cv, "VideoCapture", make):
            z = reader().analizar(p)
        assert streams
        extra = z["event"] and not z["original73"]
        save(
            out,
            dict(
                key=key,
                mode=mode,
                hand=r["seed"],
                frames=max(x.changed for x in streams),
                previous=bool(z["original73"]),
                now=bool(z["event"]),
                new=bool(extra),
                reason=z["reason74"],
                policy=sha(HERE / "Politica.json"),
            ),
        )
    return read(out)


if __name__ == "__main__":
    check()
    ROOT.mkdir(exist_ok=True)
    jobs = []
    for name in TEST:
        folder = HOME / "mixto"
        a = read(folder / (name + ".json"))
        for j in range(48):
            for mode in ("pulso", "cromatica"):
                jobs.append((folder / name, a[j * 18 + 1], mode))
    cases = []
    with ProcessPoolExecutor(int(os.getenv("WORKERS", "2"))) as pool:
        for i, s in enumerate(pool.map(job, jobs)):
            assert s["policy"] == sha(HERE / "Politica.json")
            cases.append(s)
            if i % 32 == 31:
                print(i + 1, flush=True)
    out = {
        m: dict(
            count=len(v),
            effective=sum(s["frames"] > 0 for s in v),
            before=sum(s["previous"] for s in v),
            after=sum(s["now"] for s in v),
            new=sum(s["new"] for s in v),
        )
        for m in ("pulso", "cromatica")
        if (v := [s for s in cases if s["mode"] == m])
    }
    print(out)
    save(HERE / "LuzTemprana.json", dict(summary=out, cases=cases))
