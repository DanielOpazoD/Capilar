"""Indicadores visuales de pérdida de detalle. No se lee el CRF del contenedor."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
B = HERE.parents[1] / "build/ciclos360"
PREV = B.parent / "ciclos354"


def visual(path, start):
    # Submuestreo temporal de los segundos 7 a 9,75 tras la retirada detectada.
    # El mismo lector se usa con archivos locales fuera del simulador.
    video = cv.VideoCapture(str(path))
    try:
        rate = video.get(cv.CAP_PROP_FPS)
        if not np.isfinite(rate) or rate < 10 or start is None:
            return None
        a = round((start + 7) * rate)
        if not video.set(cv.CAP_PROP_POS_FRAMES, a):
            return None
        images = []
        for i in range(round(rate * 2.75)):
            if not video.grab():
                break
            if i % max(1, round(rate / 6)):
                continue
            ok, raw = video.retrieve()
            if not ok:
                return None
            h, w = raw.shape[:2]
            # La distribución de entrenamiento no cubre HD ni otras orientaciones.
            if min(h, w) < 96 or max(h, w) > 384:
                return None
            images.append(cv.cvtColor(raw, cv.COLOR_BGR2YCrCb)[8 : h - 8, 8 : w - 8])
        if len(images) < 10:
            return None
        z = np.stack(images).astype(np.int16)

        def features(u):
            dt = np.abs(np.diff(u, axis=0))
            dh = np.abs(np.diff(u, axis=2))
            dv = np.abs(np.diff(u, axis=1))
            flat = (dh[:, :, :-1] == 0) & (dh[:, :, 1:] == 0)

            def ratio(h, v):
                return (h[:, :, 7::8].mean() + v[:, 7::8].mean() + 0.06) / (
                    h.mean() + v.mean() + 0.06
                )

            return [
                float(np.mean(dt == 0)),
                float(np.mean(dt <= 1)),
                float(np.minimum(dt, 6).mean()),
                float(flat.mean()),
                float(np.mean(dh == 0)),
                float(np.minimum(dh, 6).mean()),
                float(ratio(dh, dv)),
                float(np.mean(np.abs(np.diff(u, n=2, axis=1)) == 0)),
            ]

        return features(z[:, :, :, :1]) + features(z[:, :, :, 1:])
    finally:
        video.release()


def extract(item):
    folder, key = item
    path = folder / "clips" / (key + ".mp4")
    q = json.loads((folder / "fotos" / (key + ".json")).read_text())
    assert sha256(path.read_bytes()).hexdigest() == q["sha"]
    return key, {"sha": q["sha"], "x": visual(path, q.get("start"))}


def jobs(stage):
    if stage == "anterior":
        for folder in (PREV, PREV / "reserva"):
            for p in sorted((folder / "meta").glob("*.json")):
                if 28403001 <= int(p.stem) <= 28406020:
                    for r in json.loads(p.read_text()):
                        yield folder, r["key"]
    else:
        from preparar355 import ready

        from banco360 import SETS

        for seed in SETS[stage]:
            p = B / "meta" / (str(seed) + ".json")
            ready(p)
            for r in json.loads(p.read_text()):
                ready(B / "fotos" / (r["key"] + ".json"))
                yield B, r["key"]


def init():
    cv.setNumThreads(1)


if __name__ == "__main__":
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for k in sys.argv[1:]:
            out = {}
            for i, (key, r) in enumerate(pool.map(extract, jobs(k)), 1):
                out[key] = r
                if i % 160 == 0:
                    print(k, i, flush=True)
            dst = B / f"calidad_{k}.json"
            tmp = dst.with_suffix(".tmp")
            tmp.write_text(json.dumps(out, allow_nan=False))
            tmp.replace(dst)
            print(
                k, len(out), sum(v["x"] is not None for v in out.values()), flush=True
            )
