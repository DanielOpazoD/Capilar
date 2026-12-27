"""Renovar el ruido tras el cruce y transferir una señal atenuada a la parada de la misma mano."""

import os
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import patch

import banco69
import cv2 as cv
import numpy as np
import torch
from banco63 import pool_init
from banco68 import Shade
from capas66 import save

from banco72 import HERE, TEST, fields, series
from gemelos72 import BASE, WORK, scalar
from lector_b72 import LectorB72
from lotes72 import read

PLACE = BASE / "placebo"
NEG = BASE / "pulso"


class Switch:
    def __init__(self, r):
        self.begin = -round(r["start"] * 30)
        self.index = self.begin
        self.T = r["goal"]
        self.original = np.random.default_rng(r["noise"])
        self.after = np.random.default_rng([720091, int(r["noise"])])

    def standard_normal(self, *args, **kwargs):
        model = self.original if self.index / 30 <= self.T else self.after
        self.index += 1
        return model.standard_normal(*args, **kwargs)


class NumpyCamera:
    """Cambiar solo el emisor de ruido de paint. Las demás operaciones siguen en NumPy."""

    def __init__(self, r):
        self.switch = Switch(r)
        self.random = SimpleNamespace(default_rng=lambda seed: self.switch)

    def __getattr__(self, key):
        return getattr(np, key)


def prefix(path, count):
    cap = cv.VideoCapture(str(path))
    h = sha256()
    try:
        for _ in range(count):
            ok, im = cap.read()
            assert ok
            h.update(im)
    finally:
        cap.release()
    return h.digest()


def render(job):
    name, j, r, neg = job
    bank = list(series(name, r["seed"]))
    case, h, *_ = bank[j]
    stop, hand, *_ = bank[j + 1]
    assert case["key"] == r["key"] and stop["key"] == neg["key"] and neg["T"] is None
    h.baseMaps = {}
    camera = Shade(case, h)
    camera.refine = True
    proxy = NumpyCamera(case)
    with patch.object(banco69, "np", proxy):
        meta = banco69.paint(h, case, PLACE, camera, fields)
    assert proxy.switch.index == 301
    assert meta["sha256"] != r["sha"]
    target = r["key"] + ".mp4"
    count = int(np.floor(r["T"] * 30)) + 1 + round(r["start"] * 30)
    sig = prefix(BASE / name / "clips" / target, count)
    assert sig == prefix(PLACE / target, count)
    for _ in range(1200):
        if (WORK / target).exists() and (WORK / target).stat().st_size > 500:
            break
        time.sleep(1)
    assert sig == prefix(WORK / target, count)
    # La parada reutiliza la misma geometría y su proyección por fotograma.
    if not hasattr(hand, "baseMaps"):
        hand.baseMaps = {}
    camera = Shade(stop, hand)
    camera.refine = True

    def altered(hand, cfg, t):
        y, i, w, d, z = fields(hand, cfg, t)
        u = np.maximum(0.0, t - case["goal"]) / case["duration"]
        pulse = case["flare"] * u**2 * np.exp(2 * (1 - u))
        pulse = np.minimum(pulse, 0.90 * np.maximum(d - 0.10, 0.0))
        assert z is None and (d - pulse).min() > 0.10 and pulse.max() > 0
        return y - pulse[:, None], i, w, d - pulse, z

    mod = banco69.paint(hand, stop, NEG, camera, altered)
    return r, neg, meta["sha256"], mod["sha256"]


def main():
    for folder in (PLACE, NEG):
        folder.mkdir(exist_ok=True)
    jobs = []
    for name in TEST:
        rows = read(BASE / (name + ".json"))
        jobs.extend((name, i % 6, r, rows[i + 1]) for i, r in enumerate(rows) if r["mode"] == "rebote")
    assert len(jobs) == 172
    cv.setNumThreads(1)
    torch.set_num_threads(1)
    actor = LectorB72()
    rec = []
    with ProcessPoolExecutor(int(os.getenv("NCPU", "2")), initializer=pool_init) as pool:
        for n, (a, b, h, g) in enumerate(pool.map(render, jobs)):
            placebo = scalar(actor, PLACE / (a["key"] + ".mp4"), a, h)
            neg = scalar(actor, NEG / (b["key"] + ".mp4"), b, g)
            rec.append(
                dict(
                    key=a["key"],
                    seed=a["seed"],
                    glove=a["glove"],
                    originalT=a["T"],
                    placebo=placebo,
                    negative=neg,
                )
            )
            if n % 24 == 23:
                print(n + 1, flush=True)
    save(PLACE / "resultados.json", rec)
    while not (WORK / "datos.json").exists():
        time.sleep(1)
    original = {s["key"]: s for s in read(WORK / "datos.json")}
    assert set(original) == {r["key"] for r in rec}

    def summary(rows):
        out = dict(pairs=len(rows), hands=len({r["seed"] for r in rows}))
        for variant in ("plain", "placebo"):
            comp = []
            for r in rows:
                data = original[r["key"]]
                comp.append((data["a"], data["b"] if variant == "plain" else r["placebo"]))
            delta = [abs(a["time"] - b["time"]) for a, b in comp if a["valid"] and b["valid"]]
            out[variant] = dict(
                onlyOriginal=sum(a["accepted"] and not b["accepted"] for a, b in comp),
                onlyVariant=sum(b["accepted"] and not a["accepted"] for a, b in comp),
                both=sum(a["accepted"] and b["accepted"] for a, b in comp),
                readingsCompared=len(delta),
                maxShift=max(delta, default=None),
                meanShift=float(np.mean(delta)) if delta else None,
            )
        out["control"] = dict(
            inherited=sum(s["negative"]["fp"] and not s["negative"]["accepted"] for s in rows),
            addedA=sum(s["negative"]["offered"] for s in rows),
            addedB=sum(s["negative"]["accepted"] for s in rows),
        )
        return out

    report = {
        k: summary(v)
        for k, v in [
            ("all", rec),
            ("bare", [r for r in rec if not r["glove"]]),
            ("glove", [r for r in rec if r["glove"]]),
        ]
    }
    save(HERE / "Placebo.json", report)
    print(report["all"])


if __name__ == "__main__":
    main()
