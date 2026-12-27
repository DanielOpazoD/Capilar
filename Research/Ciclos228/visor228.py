"""Generar una revisión local de la trayectoria y las observaciones ópticas. Sin T90."""

import os, html, json, argparse
from pathlib import Path
from urllib.parse import quote
import cv2 as cv
import numpy as np
from anatomia228 import describe, choose
from anatomia222 import c
from rutas228 import ROOT, read
from sello228 import verify


def source(path, t):
    cap = cv.VideoCapture(str(path))
    i = 0
    begin = None
    try:
        while i < len(t):
            ok, a = cap.read()
            if not ok:
                break
            s = cap.get(cv.CAP_PROP_POS_MSEC) / 1000.0
            if begin is None:
                begin = s
            if abs(s - begin - t[i]) < 1e-5:
                yield cv.resize(a, (288, 512), interpolation=cv.INTER_AREA)
                i += 1
    finally:
        cap.release()


def grid(frame, h):
    center = np.array(h["center"]) + 0.5
    radius = h["radius"]

    # Orientación de la falange por continuidad de los dos bordes laterales.
    def orient(a):
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        pts = np.array(
            [
                [s * r, y]
                for y in np.linspace(0.55, 2.2, 7)
                for s in (-1, 1)
                for r in (0.76, 1.24)
            ]
        )
        xx, yy = ((center + radius * pts @ R.T) * [6, 6.4]).astype("i").T
        if min(xx.min(), yy.min()) < 0 or xx.max() >= 288 or yy.max() >= 512:
            return -1, R
        p = frame[yy, xx].astype(float).reshape(7, 2, 2, 3)
        return np.median(np.linalg.norm(p[:, :, 0] - p[:, :, 1], axis=2), 0).min(), R

    R = max((orient(a) for a in np.deg2rad(np.arange(-36, 37, 3))), key=lambda k: k[0])[
        1
    ]
    angles = np.arange(8) * np.pi / 4
    ring = np.stack([np.cos(angles), np.sin(angles)], 1)
    tip = np.vstack([np.zeros((1, 2)), 0.28 * ring[::2], 0.57 * ring])
    base = np.array([[-0.36, 1.65], [0, 1.65], [0.36, 1.65], [-0.2, 1.94], [0.2, 1.94]])
    return ((center + radius * np.vstack([tip, base]) @ R.T) * [6, 6.4]).astype("f")


def edges(v):
    # Gradientes con nivel local eliminado para reducir el efecto de la propia recuperación.
    im = cv.cvtColor(v, cv.COLOR_BGR2GRAY).astype("f")
    return np.clip(128 + 2.5 * (im - cv.GaussianBlur(im, (0, 0), 3)), 0, 255).astype(
        "u1"
    )


def track(path):
    verify()
    cv.setNumThreads(1)
    t, x = c.atlas80.decode(path)
    d = describe(t, x)
    k = choose(d)
    if not k:
        raise ValueError("No se encontró un pulpejo estable para revisar")
    anchor = d["t"]
    w = read(ROOT / "Ruido.json")["w"]
    frames = []
    times = []
    for s, v in zip(t, source(path, t)):
        if s - anchor > 0.42 and s - anchor <= 9.9:
            frames.append(v)
            times.append(s)
        if s - anchor > 9.9:
            break
    if len(frames) < 3:
        raise ValueError("La retirada no tiene suficientes fotogramas posteriores")
    idx = int(np.argmin(abs(np.array(times) - anchor - 0.58)))
    pts = grid(frames[idx], d[k])
    origin = edges(frames[idx])
    out = []
    for s, v in zip(times, frames):
        gray = edges(v)
        opts = dict(winSize=(31, 31), maxLevel=2, minEigThreshold=1e-5)
        track, ok, err = cv.calcOpticalFlowPyrLK(origin, gray, pts, None, **opts)
        back, good, _ = cv.calcOpticalFlowPyrLK(gray, origin, track, None, **opts)
        inside = ((track > 7) & (track < [281, 505])).all(1)
        valid = (
            inside
            & ok.ravel().astype(bool)
            & good.ravel().astype(bool)
            & (np.linalg.norm(back - pts, axis=1) < 1.5)
            & (err.ravel() < 16.0)
        )
        if valid.sum():
            shift = track - pts
            valid &= np.linalg.norm(shift - np.median(shift[valid], 0), axis=1) < 6
        coords = []
        val = []
        for point, yes in zip(track, valid):
            if not yes:
                coords.append(None)
                val.append(np.nan)
                continue
            px, py = np.rint(point).astype(int)
            rgb = (
                np.median(v[py - 5 : py + 6, px - 5 : px + 6].reshape(-1, 3), 0)[::-1]
                / 255.0
            )
            lin = np.where(rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
            r, g, b = 4 * np.log(0.012 + lin)
            coords.append([round(float(y), 2) for y in point])
            val.append(float(g - r - w * (g - b)))

        def group(a, n):
            a = np.array(a)
            a = a[np.isfinite(a)]
            return round(float(np.median(a)), 5) if len(a) >= n else None

        out.append(
            dict(
                t=round(float(s), 5),
                xy=coords,
                tip=group(val[:13], 7),
                shaft=group(val[13:], 3),
            )
        )
    return dict(t=anchor, reference=times[idx], samples=out)


def render(path, dest):
    vals = track(path)
    link = html.escape(quote(os.path.relpath(path.resolve(), dest.resolve().parent)))
    template = (ROOT / "Visor.in.html").read_text()
    with dest.open("x") as f:
        f.write(
            template.replace("@@SOURCE@@", link).replace(
                "@@DATA@@", json.dumps(vals, allow_nan=False)
            )
        )
    print(
        "Cuadros posteriores con señal en ambas áreas",
        sum(r["tip"] is not None and r["shaft"] is not None for r in vals["samples"]),
        len(vals["samples"]),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("destino", type=Path)
    args = p.parse_args()
    render(args.video, args.destino)
