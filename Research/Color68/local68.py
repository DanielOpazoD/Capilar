"""Inspección óptica privada y local. Sin etiquetas, controles simulados ni cifra de T90."""

import argparse
import json
import os
import secrets
import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np
import torch
from inferir67 import run as track
from visor67 import encode

from banco68 import HERE, ROOT
from inferir68 import run
from lector68 import Lector68
from muestras68 import observe
from visor68 import small


def sample_file(path):
    cap = cv.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError("El Mac no pudo leer este video.")
    stamps = []
    frames = []
    images = []
    base = None
    last = -1
    try:
        while len(stamps) < 64:
            ok, image = cap.read()
            if not ok:
                break
            t = cap.get(cv.CAP_PROP_POS_MSEC) * 0.001
            if base is None:
                base = t
            t -= base
            if not np.isfinite(t) or t <= last:
                raise ValueError("Las marcas temporales no son crecientes.")
            last = t
            if t >= 16.0:
                break
            goal = len(stamps) / 4
            if t + 1.0e-6 < goal:
                continue
            if t > goal + 0.050001:
                raise ValueError("Faltan fotogramas para observar el pulpejo a 4 Hz.")
            h, w = image.shape[:2]
            if abs(w / h - 9 / 16) > 0.04:
                raise ValueError("Para esta prueba usa una toma vertical 9∶16.")
            stamps.append(t)
            frames.append(cv.resize(image, (48, 80), interpolation=cv.INTER_AREA))
            images.append(encode(image))
    finally:
        cap.release()
    if len(stamps) < 6:
        raise ValueError("Faltan imágenes de contacto y retirada.")
    return np.asarray(stamps), np.stack(frames), images


def local(path):
    t, x, images = sample_file(path)
    reader = Lector68()
    z, q = track(reader.tracker, x[None])
    p = observe(x, z[0], q[0], t)
    if p["start"] < 0:
        raise ValueError("No se pudo identificar el primer movimiento de retirada.")
    times = t - p["start"]
    pre = times < -2.15
    if pre.sum() < 3 or (np.median(p["visible"][pre], axis=1) > 0.55).sum() < 3:
        raise ValueError("Falta una referencia visible del pulpejo en reposo antes de la presión.")
    if not p["ok"]:
        raise ValueError("No se pudo seguir la zona después de la retirada.")
    visible = (p["visible"] > 0.55) & (times >= 0.6)[:, None] & (times <= 10)[:, None]
    take = (times >= 0) & (times <= 10)
    if not visible.any():
        raise ValueError("No hay zonas despejadas con suficiente confianza.")
    est = run(reader.networks, p["pix"][None], p["rest"][None])
    base = est["base"][0].mean(0)[0]
    delta = est["delta"][0].mean(0)
    item = dict(
        t=small(times[take]),
        v=visible[take].astype(int).tolist(),
        frames=[images[i] for i in np.flatnonzero(take)],
        xyz=small(p["xy"][take]),
        raw=small(p["pix"][take, :13]),
        ref=small(p["rest"][:13]),
        correction=small(delta[take]),
        base=small(base),
    )
    return dict(
        local=True,
        examples=[dict(name="Toma local", at=float(times[visible.any(1)][0]), lab=False, data=[item])],
    )


def main():
    ap = argparse.ArgumentParser()
    choice = ap.add_mutually_exclusive_group(required=True)
    choice.add_argument("--elegir", action="store_true")
    choice.add_argument("--video", type=Path)
    args = ap.parse_args()
    cv.setNumThreads(1)
    torch.set_num_threads(3)
    if args.elegir:
        cmd = 'POSIX path of (choose file with prompt "Elige un video vertical con reposo previo. Se guardará un visor privado con fotogramas en este Mac." of type {"public.movie"})'
        proc = subprocess.run(["osascript", "-e", cmd], capture_output=True, text=True)
        if proc.returncode:
            return
        args.video = Path(proc.stdout.strip())
    try:
        obj = local(args.video.expanduser().resolve())
    except ValueError as e:
        msg = "Sin reconstrucción. " + str(e)
        print(msg)
        if args.elegir:
            subprocess.run(
                [
                    "osascript",
                    "-e",
                    "display dialog "
                    + json.dumps(msg, ensure_ascii=False)
                    + ' buttons {"Aceptar"} default button 1',
                ]
            )
        return
    html = (
        (HERE / "visor.html")
        .read_text()
        .replace("/*DATOS*/", json.dumps(obj, allow_nan=False, separators=(",", ":")))
    )
    dest = ROOT / "privado" / (secrets.token_hex(12) + ".html")
    dest.parent.mkdir(exist_ok=True, parents=True, mode=0o700)
    with os.fdopen(
        os.open(dest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w", encoding="utf-8"
    ) as fp:
        fp.write(html)
    print(dest, flush=True)
    if args.elegir:
        subprocess.run(["open", str(dest)], check=True)


if __name__ == "__main__":
    main()
