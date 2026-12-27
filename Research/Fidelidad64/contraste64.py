"""Auditoría de posibles confusiones con el borde del operador. Solo uso local."""

import sys

import cv2 as cv
import numpy as np

from anatomia64 import THRESHOLD, describe, find
from bandas64 import ROOT, band, save
from seguimiento64 import track

# Coordenadas leídas visualmente en doce bandas sin overlays. Incertidumbre de varios píxeles.
IDX = [0, 24, 51, 53, 54, 55, 56, 57, 63, 75, 93, 108]
DIST = (94.0 + np.array([67, 67, 64, 65, 65, 65, 65, 62, 60, 60, 59, 60])) / 132.0
REF = 63
MARK = DIST[IDX.index(REF)]


def test(path):
    cap = cv.VideoCapture(str(path))
    strips = {w: [] for w in (540, 270, 90)}
    while True:
        ok, img = cap.read()
        if not ok:
            break
        for w, stack in strips.items():
            frame = cv.resize(img, (w, round(w * 16 / 9)), interpolation=cv.INTER_AREA)
            s = band(
                frame,
                (np.array([109.0, 103.0]) + 0.5) * w / 270 - 0.5,
                np.array([0.24, 0.97]),
                100.0 * w / 270,
                min(132, round(100 * w / 270)),
                1.0,
                2.93,
            )
            stack.append(s)
    cap.release()
    reports = {}
    for w, stack in strips.items():
        assert len(stack) == 109
        auto = []
        guided = []
        noMotion = []
        for frame in stack:
            pos, v = find(frame, 0.90, 1.54)
            delta = track(stack[REF], frame, MARK)
            auto.append(pos if v >= THRESHOLD else np.nan)
            guided.append(MARK + delta if delta is not None else np.nan)
            noMotion.append(MARK)

        def score(z):
            x = np.array(z)
            err = np.abs(x[IDX] - DIST)
            other = np.array(IDX) != REF

            def group(u):
                a = err[u]
                return dict(
                    n=len(a),
                    correct=int((a <= 0.12).sum()),
                    off=int((a > 0.12).sum()),
                    absent=int(np.isnan(a).sum()),
                    error=describe(a[np.isfinite(a)]),
                )

            return dict(
                nTracked=int(np.isfinite(x).sum()),
                check=group(other),
                pressed=group(np.array(IDX) < 56),
                open=group((np.array(IDX) >= 56) & other),
            )

        reports[str(w)] = {
            k: score(a) for k, a in [("linea", auto), ("seguimiento", guided), ("quieto", noMotion)]
        }
        print(
            w,
            [
                (k, v["nTracked"], v["check"]["correct"], v["check"]["off"])
                for k, v in reports[str(w)].items()
            ],
        )
        np.savetxt(
            ROOT / f"contraste{w}.csv",
            np.column_stack((auto, guided, noMotion)),
            delimiter=",",
            fmt="%.5f",
        )
    save(ROOT / "contraste.json", reports)


if __name__ == "__main__":
    test(sys.argv[1])
