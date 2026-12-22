"""Compara dos muestras del mismo registro sin dar al lector los desenlaces."""

import argparse
from pathlib import Path

import cv2 as cv
import numpy as np
from fuentes230 import CENTER, RADIUS, clips

from banco241 import EVAL, TIMES, C, R, controls, palms, sequence
from mapa241 import GROUPS, UV, Map241

cv.setNumThreads(1)
TIP = ["trece", "mapa"]
NAMES = ["directa", "cerca", "lejos"]


def reconstruct(sample, group):
    sub = GROUPS[group]
    keep = sample.valid[sub]
    if keep.sum() <= len(keep) // 2:
        return None
    p = UV[sub][keep]
    quality = sample.quality[sub][keep]
    d2 = ((EVAL[:, None, :] - p[None, :, :]) ** 2).sum(2)
    w = quality[None] * np.exp(-d2 / 0.092)
    w /= np.maximum(w.sum(1, keepdims=True), 1e-12)
    supports = d2.min(1) < 0.49**2
    return supports, w, p


def evaluate(sample, pos, ideal):
    # Mismo soporte geométrico para los tres métodos de corrección de luz.
    out = np.full((2, len(EVAL), 7), np.nan)
    for i, group in enumerate(TIP):
        rec = reconstruct(sample, group)
        if rec is None:
            continue
        use, w, p = rec
        sub = GROUPS[group]
        ok = sample.valid[sub]
        shift = sample.xy[sub][ok] - C - p * R
        simple = C + R * EVAL + w @ shift
        a = np.column_stack((np.ones(len(p)), p))
        b = np.column_stack((np.ones(len(EVAL)), EVAL))
        h = a.T * sample.quality[sub][ok]
        rot = np.linalg.solve(h @ a + np.diag([0.001, 0.05, 0.05]), h @ shift)
        estimate = C + R * EVAL + b @ rot + w @ (shift - a @ rot)
        out[i, use, 5] = np.linalg.norm(simple - pos, axis=1)[use]
        out[i, use, 0] = np.linalg.norm(estimate - pos, axis=1)[use]
        v = w @ sample.green[sub][ok]
        blue = sample.blue[sub][ok]
        if np.isfinite(blue).all():
            out[i, use, 4] = (v - ideal - w @ blue)[use]
        _, signal = sample.signal(group)
        if signal is not None:
            out[i, use, 6] = (w @ signal - ideal)[use]
        for j, key in enumerate(NAMES):
            correction = 0.0 if j == 0 else sample.summary(key)
            if correction is not None:
                out[i, use, j + 1] = (v - ideal - correction)[use]
    return out


def hybrid(pilot):
    pics = palms(pilot)
    scores = np.full((len(pics), len(TIMES), 4, 2, len(EVAL), 7), np.nan, dtype="f")
    invalid = np.zeros((len(pics), 3, 2, 2), int)
    for i, image in enumerate(pics):
        mapper = Map241(image, C, [0, R])
        for t, (images, pos, ideal, _) in enumerate(
            sequence(image, i, 241875 + i + (0 if pilot else 9000))
        ):
            for j, a in enumerate(images):
                scores[i, t, j] = evaluate(mapper.read(a), pos, ideal)
        for j, control in enumerate(controls(image, pics[(i + 1) % len(pics)])):
            result = mapper.read(control)
            for k, group in enumerate(TIP):
                mask = result.valid[GROUPS[group]]
                region = (
                    C[0] + R * UV[GROUPS[group], 0] >= C[0]
                    if j == 2
                    else np.ones(len(mask), bool)
                )
                invalid[i, j, k] = [
                    int(result.summary(group) is not None),
                    (region & mask).sum(),
                ]
        print(i + 1, end=" ", flush=True)
    return {"scores": scores, "invalid": invalid}


def field():
    # Comparar el mismo video con una copia que solo cambia de pose.
    center = (CENTER + 0.5) * 2 - 0.5
    out = np.full((18, 6, 2, 2, 6), np.nan)
    for i, frames in enumerate(clips()):
        reader = Map241(frames[0], center, [0, 2 * RADIUS])
        for k, frame in enumerate(frames[1:]):
            a = 2 * np.pi * k / 6 + 0.13 * i
            m = cv.getRotationMatrix2D(tuple(map(float, center)), 8.0 * np.sin(a), 1.0)
            m[:, 2] += [7.0 * np.cos(a), 4.0 * np.sin(a)]
            shifted = cv.warpAffine(
                frame,
                m,
                (frame.shape[1], frame.shape[0]),
                borderMode=cv.BORDER_REPLICATE,
            )
            for j, version in enumerate([frame, shifted]):
                sample = reader.read(version)
                for n, key in enumerate(TIP):
                    values = sample.summary(key)
                    if values is None:
                        continue
                    out[i, k, j, n, 0] = values
                    for b, witness in enumerate(["cerca", "lejos"]):
                        correction = sample.summary(witness)
                        if correction is not None:
                            out[i, k, j, n, 1 + b] = values - correction
                    use = sample.valid[GROUPS[key]]
                    color = (sample.green - sample.blue)[GROUPS[key]][use]
                    if np.isfinite(color).all():
                        out[i, k, j, n, 3] = np.median(color)
                    _, signal = sample.signal(key)
                    if signal is not None:
                        out[i, k, j, n, 4] = np.median(signal)
                    out[i, k, j, n, 5] = use.mean()
    return {"delta": out[:, :, 1] - out[:, :, 0], "support": out[..., 5]}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("set", choices=["piloto", "prueba", "video"])
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    np.savez_compressed(
        args.dest, **(field() if args.set == "video" else hybrid(args.set == "piloto"))
    )
