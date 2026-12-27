"""Prueba adicional de semejanza durante el contacto. No se calcula T90 con la toma local."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2 as cv
import numpy as np
from anatomia64 import THRESHOLD, TOL, find
from bandas64 import band, save

from datos65 import HERE, ROOT
from piel65 import ARMS

COVERED = (-1.20, -0.60, -0.05)
FREE = (0.6, 0.85, 1.35, 1.8)


# Misma definición geométrica para el punto oscuro, siempre en el interior de la falange.
def examine(path, origin, v, d, indices, positions):
    cap = cv.VideoCapture(str(path))
    assert cap.isOpened()
    data = []
    try:
        for i in range(max(indices) + 1):
            if not cap.grab():
                raise ValueError("Falta el fotograma de control")
            if i not in indices:
                continue
            ok, img = cap.retrieve()
            assert ok
            assert img.shape[0] * 9 == 16 * img.shape[1]
            scale = 90 / img.shape[1]
            frame = cv.resize(img, (90, 160), interpolation=cv.INTER_AREA)
            strip = band(frame, (origin + 0.5) * scale - 0.5, v, d * scale, 18)
            loc, contrast = find(strip)
            delta = loc - positions[len(data)]
            data.append([loc, contrast, delta])
    finally:
        cap.release()
    assert len(data) == 7
    z = np.array(data)

    def measure(a):
        ok = a[:, 1] >= THRESHOLD
        return dict(
            contrast=float(np.median(a[:, 1])),
            visible=int(ok.sum()),
            samples=len(a),
            displaced=int((ok & (abs(a[:, 2]) > TOL)).sum()),
            closer=int((ok & (a[:, 2] < -TOL)).sum()),
            medianShift=float(np.median(a[:, 2])),
        )

    return dict(
        pressed=measure(z[:3]),
        open=measure(z[3:]),
        ratio=float(np.median(z[:3, 1]) / max(0.1, np.median(z[3:, 1]))),
    )


def synthetic():
    raw = json.loads((ROOT / "prueba65.json").read_text())
    meta = {(r["seed"], r["arm"]): r for r in raw if r["case"] == "rapido"}
    with np.load(ROOT / "prueba65-still.npz", allow_pickle=False) as z:
        samples = {
            (seed, ARMS[mode]): (z["top"][j], z["v"][j], z["d"][j], z["location"][j])
            for j, (seed, mode) in enumerate(zip(z["seed"], z["mode"]))
        }
    eligible = sorted(s for s, k in samples if k == ARMS[0] and all((s, a) in samples for a in ARMS))
    assert len(eligible) == 74

    def run(args):
        r = meta[args]
        tip, v, d, location = samples[args]
        ix = [round((r["start"] + sec) * r["fps"]) for sec in COVERED + FREE]
        assert r["release"] < FREE[0]
        return examine(
            ROOT / "prueba65/clips" / (r["key"] + ".mp4"), tip, v, d, ix, [location] * len(ix)
        )

    results = {}
    with ThreadPoolExecutor(max_workers=5) as pool:
        for arm in ARMS:
            cases = list(pool.map(run, [(s, arm) for s in eligible]))

            def group(g):
                a = [c[g] for c in cases]
                return dict(
                    n=len(a),
                    displaced=sum(x["displaced"] > x["samples"] / 2 for x in a),
                    closer=sum(x["closer"] > x["samples"] / 2 for x in a),
                    visible=sum(x["visible"] > x["samples"] / 2 for x in a),
                    strength=np.percentile([x["contrast"] for x in a], [10, 50, 90, 100]).tolist(),
                )

            results[arm] = dict(pressed=group("pressed"), open=group("open"))
    save(HERE / "Contacto.json", results)
    print(results)
    return results


def local(path):
    from contraste64 import DIST, IDX

    indices = [0, 24, 51, 63, 75, 93, 108]
    ref = [DIST[IDX.index(i)] for i in indices]
    # La única referencia humana se mide solo aquí. Las coordenadas pertenecen a la revisión de 64.
    cap = cv.VideoCapture(str(path))
    n = 0
    while cap.grab():
        n += 1
    assert n == 109  # El contenedor anuncia 118 muestras, el decodificador entrega 109 imágenes.
    width = cap.get(cv.CAP_PROP_FRAME_WIDTH)
    cap.release()
    m = examine(
        path,
        (np.array([109.0, 103.0]) + 0.5) * width / 270 - 0.5,
        np.array([0.24, 0.97]),
        100 * width / 270,
        indices,
        ref,
    )
    save(ROOT / "ejemplo-contacto.json", m)
    print(m)


if __name__ == "__main__":
    results = synthetic()
    if len(sys.argv) > 1:
        local(Path(sys.argv[1]))
