"""Exploración relativa de color en la grabación local. Nunca emite un T90."""

import argparse, json, os, html
from pathlib import Path
from urllib.parse import quote
import numpy as np
import cv2 as cv
from visor228 import source, track, c
from rutas234 import ROOT


def sample(frame, xy):
    # Misma aproximación a RGB lineal que en el ensayo 238, en orden BGR de OpenCV.
    image = cv.GaussianBlur((frame.astype("f") / 255) ** 2.15, (5, 5), 1.05)
    out = np.full((18, 3), np.nan)
    clipped = []
    for i, point in enumerate(xy):
        if point is not None:
            j, k = np.rint(point).astype(int)
            patch = image[k - 4 : k + 5, j - 4 : j + 5]
            val = np.median(patch, axis=(0, 1))
            rgb = np.median(frame[k - 4 : k + 5, j - 4 : j + 5], axis=(0, 1))
            if i < 13 and rgb[2] >= 254:
                clipped.append(i)
            valid = (rgb < 254) & (rgb > 1)
            out[i, valid] = np.log(val[valid].clip(0.003))
    return out, clipped


def inspect(path):
    d = track(path)
    rows = d["samples"]
    t, _ = c.atlas80.decode(path)
    values = []
    for time, frame in zip(t, source(path, t)):
        if abs(rows[len(values)]["t"] - time) < 1e-4:
            row = rows[len(values)]
            v, clipped = sample(frame, row["xy"])
            row["clipped"] = clipped
            row["saturated"] = len(clipped)
            values.append(v)
            if len(values) == len(rows):
                break
    if len(values) != len(rows):
        raise ValueError("No se pudo reproducir la secuencia de tiempos.")
    ref = max(
        range(len(values)), key=lambda j: (int(np.isfinite(values[j]).all(1).sum()), j)
    )
    d["reference"] = rows[ref]["t"]
    x = np.array(values) - values[ref]
    for row, v in zip(rows, x):
        r = v[:, 1] - v[:, 2]
        b = v[:, 1] - v[:, 0]
        ok = np.isfinite(b)

        def med(s, min_count):
            m = s[np.isfinite(s)]
            return round(float(np.median(m)), 5) if len(m) >= min_count else None

        row["gb"] = med(b[:13], 7)
        shaft = med(b[13:], 3)
        row["corrected"] = (
            None if row["gb"] is None or shaft is None else round(row["gb"] - shaft, 5)
        )
        row["raw"] = med(r[:13], 7)
        row["ref"] = med(r[13:], 3)
        row["contrast"] = (
            None
            if row["raw"] is None or row["ref"] is None
            else round(row["raw"] - row["ref"], 5)
        )
        # Ajustar una constante y dos componentes angulares del cambio de luz en la corona.
        sel = ok[5:13]
        row["asymmetry"] = None
        row["direction"] = None
        if sel.sum() >= 6:
            ring = np.arange(8) * np.pi / 4
            basis = np.column_stack([np.ones(8), np.cos(ring), np.sin(ring)])
            m = np.linalg.lstsq(basis[sel], v[5:13, :2][sel].mean(1), rcond=None)[0][1:]
            row["asymmetry"] = round(float(np.linalg.norm(m)), 5)
            row["direction"] = int(np.argmax(basis[:, 1:] @ m)) + 5
        for k in ["tip", "shaft"]:
            row.pop(k)
    return d


def render(path, out):
    d = inspect(path)
    link = html.escape(quote(os.path.relpath(path.resolve(), out.resolve().parent)))
    tpl = (ROOT / "Visor.in.html").read_text()
    with out.open("x") as stream:
        stream.write(
            tpl.replace("@@SOURCE@@", link).replace(
                "@@DATA@@", json.dumps(d, allow_nan=False)
            )
        )
    print("Cuadros y valores relativos en la referencia local")
    print(
        "Rojo desde 254",
        sum(r["saturated"] for r in d["samples"]),
        "de",
        sum(sum(bool(k) for k in r["xy"][:13]) for r in d["samples"]),
        "en",
        sum(r["saturated"] > 0 for r in d["samples"]),
        "cuadros",
    )
    for key in ("raw", "ref", "contrast", "asymmetry", "gb", "corrected"):
        v = [r[key] for r in d["samples"] if r[key] is not None]
        if v:
            print(key, len(v), min(v), max(v), v[0], v[-1])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("destino", type=Path)
    a = p.parse_args()
    render(a.video, a.destino)
