"""Interfaz experimental local para video vertical sin etiquetas ni intercambio de datos."""

from pathlib import Path
import argparse, json
import numpy as np
import cv2 as cv
from sellar532 import verify
from tejido529 import sample
from optica528 import read
from politica532 import run
from reposo532 import compare


def short(path, baseline=None):
    verify()
    f, t = read(path)
    if t[-1] > 4.15 or np.max(np.diff(t)) > 0.085:
        return dict(t90=None, reason="Fuera del protocolo corto")
    a, z = sample(f, t)
    ref = None
    if baseline:
        before, _ = read(baseline, 0, 21)
        ref = compare(np.concatenate([before[:16], f[-1:]]), z)[None]
    v = run(a[None], [dict(quality=z["quality"])], ref)[0]
    result = v["backup" if baseline else "primary"]
    d = v["features"]
    return dict(
        mode="532 con referencia" if baseline else "532 corto",
        **z,
        t90=result,
        change=v["signal"],
        reason="T90 experimental"
        if result
        else (
            "Señal sin confirmación del T90"
            if v["signal"]
            else "Evidencia insuficiente"
        ),
        windows=d.get("n", 0),
        agreement=d.get("agree"),
        track=d.get("track"),
        saturation=d.get("sat"),
    )


def analyze(path, baseline=None):
    stream = cv.VideoCapture(str(path))
    try:
        if not stream.isOpened():
            raise ValueError("Video ilegible")
        w, h, fps, n = [
            stream.get(k)
            for k in (
                cv.CAP_PROP_FRAME_WIDTH,
                cv.CAP_PROP_FRAME_HEIGHT,
                cv.CAP_PROP_FPS,
                cv.CAP_PROP_FRAME_COUNT,
            )
        ]
    finally:
        stream.release()
    if h <= 0 or abs(w / h - 9 / 16) > 0.04 or fps <= 0:
        return dict(t90=None, reason="Formato fuera del protocolo")
    if n / fps <= 4.20:
        return short(path, baseline)
    if baseline:
        raise ValueError("La comprobación separada solo aplica a la ruta corta")
    import lector526
    from video496 import extract

    lector526.verify()
    v = lector526.interpret(*extract(path))
    return dict(mode="526", result=v["526"], reason=v["reason526"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--video",
        type=Path,
        required=True,
        help="Presión en curso y retirada, o video largo para 526",
    )
    p.add_argument(
        "--reposo",
        type=Path,
        help="Toma aparte de al menos 22 fotogramas, misma posición y exposición. Se usan los primeros 16.",
    )
    opt = p.parse_args()
    print(
        json.dumps(
            analyze(opt.video, opt.reposo),
            allow_nan=False,
            ensure_ascii=False,
            indent=2,
            default=float,
        )
    )
