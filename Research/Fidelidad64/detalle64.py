"""Reproducir el último control anatómico e identificar los requisitos de soporte incumplidos."""

import os
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import cv2 as cv
import numpy as np
import torch
from extraer33 import decode
from observar36 import MIN
from registro44 import BUILD, TICKS, anatomy, sampled, supported

from bandas64 import ROOT, save
from reunir64 import SETS, load


def one(arg):
    name, key = arg
    torch.set_num_threads(1)
    t, im, _ = decode(ROOT / name / "clips" / (key + ".mp4"))
    if t[-1] < TICKS[0]:
        return name, "duración insuficiente"
    tick = max(k for k in TICKS if k <= t[-1] + 1.0e-7)
    n = np.searchsorted(t, tick + 1.0e-7, side="right")
    detail = []

    def describe(o):
        ok = supported(o)
        if ok:
            return True
        if not o:
            detail.append("sin trayectoria")
        elif "t" not in o or len(o["t"]) < 24:
            detail.append("menos de 24 instantes de calidad")
        elif o["t"][0] > 0.85:
            detail.append("inicio tardío")
        elif o["t"][-1] < MIN:
            detail.append("fin temprano")
        elif (np.diff(o["t"]) > 0.85).any():
            detail.append("intervalo sin señal")
        else:
            detail.append("geometría o señal inválida")
        return False

    try:
        _, why, _ = anatomy(sampled(t[:n], im[:n]), BUILD / "r32", eligible=describe)
    except (ValueError, cv.error, IndexError) as e:
        why = type(e).__name__
    return name, detail[0] if detail else (why or "revisar")


def audit():
    args = [(n, r["key"]) for n in SETS for r in load(n) if r["reason"] == "sin blanco"]
    counts = {n: Counter() for n in SETS}
    with ProcessPoolExecutor(int(os.getenv("NCPU", "8"))) as p:
        for n, reason in p.map(one, args):
            counts[n][reason] += 1
    for n, data in counts.items():
        save(ROOT / f"{n}-detalle.json", dict(data))
        print(n, data)


if __name__ == "__main__":
    audit()
