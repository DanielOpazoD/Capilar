"""Análisis privado de un solo ejemplo. Requiere parámetros fijados manualmente sobre esa toma."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from campo63 import CLOCK, prev, read
from registro44 import TICKS

from anatomia64 import THRESHOLD, describe, find
from bandas64 import ROOT, band, save


def measure(path):
    t, _, _ = prev.decode(path)
    _, reason = read(path)
    info = dict(
        n=len(t),
        last=float(t[-1]),
        firstCheck=TICKS[0],
        needsPost=float(CLOCK[-1]),
        reason=reason,
        tooShort=bool(t[-1] < TICKS[0]),
    )
    cap = cv.VideoCapture(str(path))
    measurements = {}
    while True:
        ok, img = cap.read()
        if not ok:
            break
        assert img.shape[1] / img.shape[0] == 9 / 16
        for w in (540, 270, 90):
            frame = cv.resize(img, (w, round(w * 16 / 9)), interpolation=cv.INTER_AREA)
            # Semilla manual sobre la primera vista despejada. El buscador no conoce la fase.
            strip = band(
                frame,
                (np.array([109.0, 103.0]) + 0.5) * w / 270 - 0.5,
                np.array([0.24, 0.97]),
                100.0 * w / 270,
                min(160, round(100 * w / 270)),
                1.0,
                2.93,
            )
            distal = find(strip, 0.90, 1.54)
            proximal = find(strip, 1.98, 2.77)
            measurements.setdefault(w, []).append((*distal, *proximal))
    cap.release()
    for w, m in measurements.items():
        a = np.array(m)
        assert (
            len(t) == len(a) == 109
        )  # control de la toma local. No generalizar a videos arbitrarios.
        out = {}
        for label, sel in [
            ("tapado", slice(0, 52)),
            ("transicion", slice(52, 57)),
            ("libre", slice(57, None)),
        ]:
            x, v, y, s = a[sel].T
            ok = v >= THRESHOLD
            both = ok & (s >= THRESHOLD)
            out[label] = dict(
                n=len(x),
                seen=int(ok.sum()),
                pos=describe(x[ok]),
                contrast=describe(v),
                both=int(both.sum()),
                separation=describe((y - x)[both]),
            )
        info[str(w)] = out
        np.savetxt(
            ROOT / f"privado{w}.csv",
            np.column_stack((t, a)),
            delimiter=",",
            header="t,distal,contraste,proximal,contraste2",
            fmt="%.5f",
        )
    save(ROOT / "privado.json", info)
    print({k: v for k, v in info.items() if k not in ["90", "270", "540"]})
    for w in ("540", "270", "90"):
        print(w, [(a["seen"], a["n"], a["pos"], a["both"]) for a in info[w].values()])


if __name__ == "__main__":
    measure(Path(sys.argv[1]))
