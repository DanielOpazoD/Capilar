"""Prueba determinista de continuidad ante reemplazo de textura."""

from pathlib import Path
import numpy as np
import cv2 as cv
from revisar import summarize
from puente import Connect, Tracker
import json

HERE = Path(__file__).resolve().parent
D = 64
CENTER = np.array([80.0, 64.0])
AXIS = np.array([0.0, D])
Y, X = np.mgrid[:160, :160].astype("f")
RADIAL = np.exp(-((X - CENTER[0]) ** 2 + (Y - CENTER[1]) ** 2) / (2 * (0.16 * D) ** 2))


def texture(rng):
    fine = rng.normal(0, 14, (160, 160)).astype("f")
    broad = rng.normal(0, 8, (10, 10)).astype("f")
    phase, rate = rng.uniform(0, 6.28), rng.uniform(0.6, 1.2)
    folds = 7 * np.sin(phase + Y * rate + np.sin(0.04 * X) * 3)
    return (
        125 + folds + cv.resize(broad, (160, 160)) + cv.GaussianBlur(fine, (0, 0), 0.8)
    )


def frame(t, T, stop, blocked, tissue, cover):
    dose = 10 ** (-t / T)
    if stop:
        dose = max(0.11, dose)
    occluded = blocked and 4 <= t < 4.5
    delta = 0.12 * D * np.sin(np.pi * t * np.array([0.4, 0.6]))
    shift = np.array([-4 * (t - 4), 5 * (t - 4)]) if occluded else delta
    scene = cover if occluded else tissue + 36 * dose * RADIAL
    image = cv.warpAffine(
        scene,
        np.column_stack([np.eye(2), shift]),
        (160, 160),
        borderMode=cv.BORDER_REFLECT_101,
    )
    return np.rint(image).clip(0, 255).astype("u1"), delta, occluded


def trial(seed, stop, blocked):
    rng = np.random.default_rng(262000 + seed)
    T = 6.25 if seed % 2 == 0 else 7.75
    tissue, cover = [texture(rng) for _ in range(2)]
    center, axis = CENTER * 3, AXIS * 3
    chain = Connect(center, axis)
    out = []
    for i in range(121):
        t = i / 12
        gray, delta, hidden = frame(t, T, stop, blocked, tissue, cover)
        if i == 0:
            anchor = Tracker(gray, center, axis)
        direct = anchor.displacement(gray)
        linked, via = chain.track(t, gray)
        assert (
            via or (direct is None and linked is None) or np.array_equal(linked, direct)
        )

        def error(x):
            if x is None:
                return np.nan
            return float(np.linalg.norm(x / 3 - delta) / D)

        out.append([hidden, error(direct), error(linked), via])
    return out


if __name__ == "__main__":
    a = np.array(
        [
            [[trial(i, s, b) for b in (False, True)] for s in (False, True)]
            for i in range(24)
        ]
    )
    r = summarize(a)
    print(json.dumps(r, indent=1))
    np.savez_compressed(HERE / "Control.npz", traces=a)
    (HERE / "Control.json").write_text(json.dumps(r, indent=1) + "\n")
