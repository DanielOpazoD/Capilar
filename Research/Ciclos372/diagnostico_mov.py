"""Diagnóstico local de retirada, sin inferir el tiempo de recuperación.

Reproduce el muestreo de reposo69.decode con un solo hilo de decodificación.
La decisión a cada escala la toma reposo69.segment sin modificar sus umbrales.
Solo se emiten agregados. No se escriben imágenes, nombres ni rutas de entrada.
"""

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from reposo69 import END, at, energy, first_two, segment

SIZES = ((48, 80), (45, 80), (96, 160), (192, 320))


def read(path):
    cv.setNumThreads(1)
    if not path.is_file():
        raise ValueError
    v = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    t = []
    frames = {s: [] for s in SIZES}
    try:
        if not v.isOpened() or v.get(cv.CAP_PROP_N_THREADS) != 1:
            raise ValueError
        while True:
            ok, image = v.read()
            if not ok:
                break
            stamp = v.get(cv.CAP_PROP_POS_MSEC) / 1000
            if not t:
                base = stamp
                h, w = image.shape[:2]
            stamp -= base
            if not np.isfinite(stamp) or (t and stamp <= t[-1]):
                raise ValueError
            if stamp >= 40:
                break
            if abs(image.shape[1] / image.shape[0] - 9 / 16) > 0.04:
                raise ValueError
            if t and stamp - t[-1] < 0.030:
                continue
            for s in SIZES:
                frames[s].append(cv.resize(image, s, interpolation=cv.INTER_AREA))
            t.append(stamp)
    finally:
        v.release()
    if len(t) < 8:
        raise ValueError
    return np.array(t), frames, [w, h]


def round3(value):
    return round(float(value), 3)


def diagnose(t, x):
    verdict = segment(t, x)
    out = {"segmentacion": verdict if isinstance(verdict, str) else "candidato"}
    if verdict != "sin retirada":
        return out
    k = at(t, np.arange(0, min(30.1, t[-1]), 0.10))
    u = t[k]
    y = x[k].astype("f")
    rest = np.median(y[:5], axis=0)
    drift = energy(y - rest)
    cut = max(4.0, float(np.max(drift[:5])) * 2.8)
    i = first_two(drift, cut, u >= 0.5)
    if i is None:
        raise ValueError
    mid = (u >= u[i] + 0.50) & (u <= u[i] + 0.97)
    hold = np.median(y[mid], axis=0)
    contrast = float(energy((hold - rest)[None])[0])
    gap = energy(y - hold)
    threshold = max(3.0, 0.125 * contrast, 2.3 * float(np.max(gap[mid])))
    step = np.r_[0.0, energy(y[1:] - y[:-1])]
    step_cut = max(3.0, 0.14 * contrast)
    after = u > u[i] + 1.02
    j = first_two(gap, threshold, after & (step > step_cut))
    if j is not None and j + 4 < len(u):
        raise ValueError
    out.update(
        entrada_s=round3(u[i]),
        umbral_separacion=round3(threshold),
        umbral_paso=round3(step_cut),
        muestras_posteriores=int(after.sum()),
        candidato_tardio=j is not None,
    )
    if not after.any():
        return out
    # Proyección espacial sin el desplazamiento medio por canal. La referencia
    # de contacto vale 0, la inicial 1. No mide flujo, tejido ni color recuperado.
    axis = rest - hold
    axis -= axis.mean((0, 1), keepdims=True)
    toward_rest = ((y[after] - hold) * axis).sum((1, 2, 3)) / np.square(axis).sum()
    out.update(
        separacion_max=round3(gap[after].max()),
        paso_max=round3(step[after].max()),
        proyeccion_max=round3(toward_rest.max()),
        proyeccion_final=round3(toward_rest[-1]),
    )
    return out


def report(path):
    t, frames, size = read(path)
    return {
        "dimensiones": size,
        "cuadros_muestreados": len(t),
        "ultimo_s": round3(t[-1]),
        "requisito_tras_retirada_s": END,
        "escalas": {
            f"{w}x{h}": diagnose(t, np.stack(frames[(w, h)])) for w, h in SIZES
        },
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video", type=Path, required=True)
    args = ap.parse_args()
    try:
        result = report(args.video)
        print(json.dumps(result, allow_nan=False, indent=2, ensure_ascii=False))
    except (OSError, ValueError, cv.error):
        ap.exit(
            2,
            "Se requiere un video vertical legible con reloj creciente y un solo hilo.\n",
        )
