"""Aplicar la intervención a los mismos bytes justo antes del H.264 del simulador."""

import json
import subprocess
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parent
PROFILE = json.loads((ROOT / "Perfil336.json").read_text())


def geometry(width, start, n, seed):
    post = np.arange(n) - start
    t = np.clip(post / 30, 0, PROFILE["span"])
    # MAD de los incrementos de un ruido normal independiente de posición.
    gen = np.random.default_rng([337, seed])
    sd = np.array(PROFILE["stepMADWidths"]) / (0.67449 * np.sqrt(2))
    e = gen.normal(size=(n, 2)) * sd
    e[(post <= 0) | (post > 30 * PROFILE["span"])] = 0
    shift = (t[:, None] * PROFILE["driftWidthsPerSec"] + e) * width
    gain = 1 + (1 - np.exp(-t[:, None] / 0.5)) * (
        np.asarray(PROFILE["witnessRatio"]) - 1
    )
    return shift, gain


class Branches:
    def __init__(self, paths, shape, start, seed, xy):
        self.paths = paths
        self.h, self.w = shape[:2]
        self.x, self.y = map(round, xy)
        self.start = start
        self.shift, self.gain = geometry(self.w, start, start + 301, seed)
        self.cmd = None
        self.index = 0
        self.stack = ExitStack()
        self.streams = {}
        self.stdin = self
        self.returncode = None
        self.raw = sha256()
        self.feed = {name: sha256() for name in paths}
        self.clip = {name: [] for name in paths}
        self.stats = {}

    def spawn(self, cmd, **kw):
        if self.cmd is not None or kw.get("stdin") != subprocess.PIPE:
            raise ValueError("Proceso inesperado")
        self.cmd = cmd
        return self

    def __enter__(self):
        try:
            for kind, p in self.paths.items():
                args = self.cmd[:-1].copy()
                if kind == "rgb":
                    args[args.index("libx264")] = "libx264rgb"
                    args[args.index("yuv420p")] = "rgb24"
                    args[args.index("-crf") + 1] = "0"
                self.streams[kind] = self.stack.enter_context(
                    subprocess.Popen([*args, str(p)], stdin=subprocess.PIPE)
                )
            return self
        except BaseException:
            self.stack.close()
            raise

    def zone(self, rgb, delta):
        x, y = np.rint([self.x + delta[0], self.y + delta[1]]).astype(int)
        d = max(2, round(self.w * 0.045))
        return rgb[
            max(0, y - d) : min(self.h, y + d + 1),
            max(0, x - d) : min(self.w, x + d + 1),
            0,
        ]

    def write(self, buf):
        a = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
        self.raw.update(buf)
        i = self.index
        d = self.shift[i]
        if i == 0:
            # Forzar luces altas según el primer cuadro sin operador, sin mirar el desenlace.
            pre = self.zone(a, [0, 0])
            q = np.quantile(pre, 1 - PROFILE["clipStress"])
            self.red = float(np.clip(252 / max(q, 1), 1, 2))
        if i <= self.start or not np.any(d):
            moved = a
        else:
            moved = cv.warpAffine(
                a,
                np.array([[1, 0, d[0]], [0, 1, d[1]]], "f"),
                (self.w, self.h),
                borderMode=cv.BORDER_REPLICATE,
            )
        for kind, p in self.streams.items():
            img = a if kind == "anterior" else moved
            if kind not in ("anterior", "movimiento"):
                gain = self.gain[i].copy()
                if kind == "altas":
                    gain[0] *= self.red
                lut = (
                    np.rint(np.arange(256)[:, None] * gain)
                    .clip(0, 255)
                    .astype("uint8")
                    .reshape(256, 1, 3)
                )
                img = cv.LUT(img, lut)
            if 15 <= i - self.start <= 51:
                self.clip[kind].append(
                    float(
                        np.mean(
                            self.zone(img, [0, 0] if kind == "anterior" else d) >= 252
                        )
                    )
                )
            pixels = img.tobytes()
            self.feed[kind].update(pixels)
            p.stdin.write(pixels)
        self.index += 1
        return len(buf)

    def __exit__(self, *exc):
        self.stack.__exit__(*exc)
        if exc[0] is None:
            if self.index != len(self.gain) or any(
                p.returncode for p in self.streams.values()
            ):
                raise RuntimeError("Película incompleta")
            self.returncode = 0
            self.stats = {k: float(np.mean(v)) for k, v in self.clip.items()}
        return False
