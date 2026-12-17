"""Descomponer la abstención «sin blanco» con el último intento anatómico, sin mover los umbrales."""

import sys
from collections import Counter

import cv2 as cv
import numpy as np
import torch
from extraer33 import decode
from leer import motion
from registro44 import BUILD, TICKS, anatomy, sampled, supported

from bandas64 import ROOT, save
from reunir64 import load


def audit(name):
    torch.set_num_threads(1)
    reasons = Counter()
    offsets = []
    seeds = set()
    for r in load(name):
        if r["reason"] != "sin blanco":
            continue
        seeds.add(r["seed"])
        t, im, _ = decode(ROOT / name / "clips" / (r["key"] + ".mp4"))
        if t[-1] < TICKS[0]:
            reasons["duración insuficiente"] += 1
            continue
        tick = max(k for k in TICKS if k <= t[-1] + 1.0e-7)
        n = np.searchsorted(t, tick + 1.0e-7, side="right")
        t, im = t[:n], im[:n]
        offsets.append(abs(t[motion(t, im)] - r["start"]))
        try:
            o, why, _ = anatomy(sampled(t, im), BUILD / "r32", eligible=supported)
        except (ValueError, cv.error, IndexError) as e:
            why = type(e).__name__
        reasons[why or "revisar"] += 1
    result = dict(
        hands=len(seeds),
        lastAttempt=dict(reasons),
        n=sum(reasons.values()),
        coarseOver05=int((np.array(offsets) > 0.5).sum()),
    )
    save(ROOT / f"{name}-motivos.json", result)
    print(name, result, flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        audit(name)
