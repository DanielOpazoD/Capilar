"""Repetir cada escena con un observador de la salida previa al redondeo RGB."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np

ROOT = Path(__file__).resolve().parent


class Tap:
    # Delegar cada operación al generador, devolviendo el valor original.
    def __init__(self):
        self.lut = None
        self.frames = []

    def __getattr__(self, k):
        return getattr(np, k)

    def rint(self, x, *a, **kw):
        result = np.rint(x, *a, **kw)
        if x.shape == (65536,):
            self.lut = x
        elif self.lut is not None and x.ndim == 3 and x.shape[-1] == 3:
            self.frames.append(self.lut[result.astype("uint16")])
        return result


def process(hand):
    from frontera204 import series, core

    with TemporaryDirectory() as folder:
        streams = []
        for i, (r, h, stage, amp) in enumerate(series("reto", hand["seed"])):
            if i not in (0, 3):
                continue
            if i == 0:
                h.baseMaps = {}
            camera = core.sim.Shade(r, h)
            camera.refine = True
            tap = Tap()
            with patch.dict(core.base.gen.PAINT.__globals__, {"np": tap}):
                out = core.paint(h, r, Path(folder), camera, core.sim.fields)
            assert out["sha256"] == hand["clips"][i]["sha"]
            assert len(tap.frames) == hand["k0"] + 301
            streams.append(tap.frames)
        result = {}
        for mode in ["float", "rgb8"]:
            first = strong = None
            run = 0
            for t, (a, b) in enumerate(zip(*streams, strict=True)):
                if mode == "rgb8":
                    a, b = np.rint(a), np.rint(b)
                if first is None and not np.array_equal(a, b):
                    first = t
                if first is None:
                    continue
                contrast = (a[:, :, 0] - a[:, :, 1]) - (b[:, :, 0] - b[:, :, 1])
                run = run + 1 if (np.abs(contrast) >= 2).sum() >= 64 else 0
                if run >= 3:
                    strong = t
                    break
            result[mode] = [first, strong]
        return dict(seed=hand["seed"], **result)


def report(hands, rows):
    pixels = json.loads((ROOT / "Huella.json").read_text())["rows"]
    stats = {}
    for mode in ["float", "rgb8", "mp4"]:
        dt = []
        for h, r, p in zip(hands, rows, pixels, strict=True):
            assert r["seed"] == h["seed"] == p["seed"]
            val = r[mode] if mode != "mp4" else p["first"][2][::2]
            dt.append((np.array(val, float) - h["k0"]) / 30 - h["T"])
        a = np.array(dt)
        stats[mode] = [
            (a <= t + 1e-10).sum(0).tolist()
            for t in [0, 0.125, 0.25, 0.5, 1, 2, np.inf]
        ]
    return stats


if __name__ == "__main__":
    import sys

    hands = json.loads((ROOT / "frontera/Escenas.json").read_text())
    path = ROOT / "Cuantizacion.json"
    if "--generar" in sys.argv:
        from frontera204 import init

        with ProcessPoolExecutor(4, initializer=init) as pool:
            rows = []
            for row in pool.map(process, hands):
                rows.append(row)
                if len(rows) % 8 == 0:
                    print(len(rows), flush=True)
        path.write_text(
            json.dumps(dict(rows=rows, report=report(hands, rows)), indent=1) + "\n"
        )
    saved = json.loads(path.read_text())
    assert report(hands, saved["rows"]) == saved["report"]
    print(saved["report"])
