"""Extraer estadísticas ópticas agregadas de una toma ya autorizada con traza revisada.
La traza es entrada de calibración. No se utiliza para medir pacientes ni decidir T90.
"""

import argparse
import csv
import json
from pathlib import Path

import cv2 as cv
import numpy as np


def patch(im, x, y, r):
    x, y = round(x * im.shape[1]), round(y * im.shape[0])
    d = int(r)
    if not (d < x < im.shape[1] - d and d < y < im.shape[0] - d):
        raise ValueError("Zona fuera de cuadro")
    a = im[y - d : y + d + 1, x - d : x + d + 1].astype("f")
    m, n = np.mgrid[-d : d + 1, -d : d + 1]
    use = m * m + n * n <= r * r
    v = a[use]
    p = v.mean(0)
    detail = a - cv.GaussianBlur(a, (0, 0), 1)
    return p, np.median(np.abs(detail[use]), axis=0), np.mean(np.any(v >= 252, axis=-1))


def capture(file, trace):
    with trace.open() as f:
        rows = list(csv.DictReader(f))
    ix = {int(r["frame"]): r for r in rows}
    if len(ix) != len(rows) or len(ix) < 30:
        raise ValueError("Traza insuficiente")
    cap = cv.VideoCapture(str(file), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    data = []
    i = 0
    try:
        while True:
            ok, a = cap.read()
            if not ok:
                break
            if i in ix:
                r = ix[i]
                assert a.shape[0] > a.shape[1]
                t = cap.get(cv.CAP_PROP_POS_MSEC) / 1000
                if abs(t - float(r["tiempo_s"])) > 0.002:
                    raise ValueError("PTS de traza incompatible")
                im = cv.resize(a, (180, 320), interpolation=cv.INTER_AREA)[:, :, ::-1]
                xy = np.array([float(r["x"]), float(r["y"])])
                ref = np.array([float(r["ref_x"]), float(r["ref_y"])])
                radius = float(r["diametro_px"]) * 0.5
                center, u, sat = patch(im, *xy, 0.19 * radius)
                control, v, clip = patch(im, *ref, 0.125 * radius)
                data.append((t, xy, ref, center, control, u, v, sat, clip))
            i += 1
    finally:
        cap.release()
    if len(data) != len(rows):
        raise ValueError("Faltan cuadros")
    t, xy, ref, center, control, u, v, sat, clip = map(
        np.asarray, zip(*data, strict=True)
    )
    assert np.all(np.diff(t) > 0) and np.isfinite(center).all() and np.min(control) > 0
    pos = np.stack([xy, ref], axis=1) * [1, 320 / 180]
    displacement = np.median(pos, axis=1)
    jitter = np.diff(displacement, axis=0)
    diff = 100 * np.log(center[:, 1] / center[:, 0]) - 100 * np.log(
        control[:, 1] / control[:, 0]
    )

    def fit(ids):
        q = displacement[ids]
        c = control[ids]
        local = t[ids] - t[0]
        weight = np.column_stack((np.ones(len(q)), local))
        drift = np.linalg.lstsq(weight, q, rcond=None)[0][1]
        a = np.median(c[local < 0.22], 0)
        b = np.median(c[local > local.max() - 0.32], 0)
        # Variación de una zona testigo. Puede contener biología además de cámara.
        return {
            "drift": drift.tolist(),
            "gain": (b / a).astype(float).tolist(),
            "detail": np.median(v[ids], 0).astype(float).tolist(),
        }

    fitA = fit(slice(None, None, 2))
    fitB = fit(slice(1, None, 2))
    fitall = fit(slice(None))
    v0 = np.median(control[::2][t[::2] < t[0] + 0.22], axis=0)
    y = (control / v0).astype(float)
    tt = t - t[0]
    progress = 1 - np.exp(-tt / 0.5)
    expected = 1 + progress[:, None] * (np.array(fitA["gain"]) - 1)
    early = tt < 0.22
    final = tt > tt[-1] - 0.32
    return {
        "decoded": i,
        "frames": len(data),
        "span": float(np.ptp(t)),
        "dt": float(np.median(np.diff(t))),
        "observed": fitall,
        "even": fitA,
        "odd": fitB,
        "stepMAD": np.median(abs(jitter - np.median(jitter, 0)), 0).tolist(),
        "visibleChange": float(np.median(diff[early]) - np.median(diff[final])),
        "clipCenter": float(sat.mean()),
        "clipWitness": float(clip.mean()),
        "witnessErrorOdd": {
            "flat": float(np.mean(abs(y[1::2] - 1))),
            "ramp": float(np.mean(abs(y[1::2] - expected[1::2]))),
        },
        "zoneDrift": [
            np.linalg.lstsq(np.column_stack([np.ones_like(t), tt]), a, rcond=None)[0][
                1
            ].tolist()
            for a in [pos[:, 0], pos[:, 1]]
        ],
    }


def profile(estimate):
    f = estimate["even"]
    drift = np.round(f["drift"], 3)
    shift = np.round(f["gain"], 2)
    if np.linalg.norm(drift) > 0.09 or not np.all((shift >= 0.68) & (shift <= 1.4)):
        raise ValueError("Desplazamiento o variación fuera de alcance")
    return {
        "driftWidthsPerSec": drift.tolist(),
        "witnessRatio": shift.tolist(),
        "span": round(estimate["span"], 1),
        "fps": round(1 / estimate["dt"]),
        "stepMADWidths": np.round(estimate["stepMAD"], 4).tolist(),
        "clipStress": round(estimate["clipCenter"], 2),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("video", "trace", "output"):
        ap.add_argument(k, type=Path)
    args = ap.parse_args()
    z = capture(args.video, args.trace)
    z["profile"] = profile(z)
    with args.output.open("x") as f:
        f.write(json.dumps(z, allow_nan=False, indent=2) + "\n")
    print(z["profile"])
