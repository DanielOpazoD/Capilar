"""Explorar fases y referencia en un archivo local. No devuelve al usuario una cifra clínica."""

import argparse
import json
import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np
import torch

from lector69 import Lector69
from reposo69 import decode


def click(frame):
    name = "Indica el centro del pulpejo en reposo. Esc cancela"
    canvas = cv.resize(frame, (360, 640), interpolation=cv.INTER_CUBIC)
    touch = []

    def select(action, x, y, *_):
        if action == cv.EVENT_LBUTTONDOWN:
            touch.extend(
                [np.clip((x + 0.5) / 360 * 48 - 0.5, 0, 47), np.clip((y + 0.5) / 640 * 80 - 0.5, 0, 79)]
            )

    cv.namedWindow(name, cv.WINDOW_AUTOSIZE)
    cv.setMouseCallback(name, select)
    cv.imshow(name, canvas)
    try:
        while not touch:
            if cv.waitKey(20) == 27 or cv.getWindowProperty(name, cv.WND_PROP_VISIBLE) < 1:
                return None
    finally:
        cv.destroyWindow(name)
    return touch


def result(t, x, reader, touch=None):
    resp = reader.observar(t, x, touch=touch)
    if "points" not in resp:
        return "Sin referencia utilizable. " + resp["reason"].capitalize() + "."
    s, p = resp["seg"], resp["points"]
    rgb = np.rint(np.median(p["rest"][:13], axis=0)).astype(int)
    return (
        f"Reposo visible desde el inicio hasta {s['before']:.2f} s ({s['precount']} cuadros).\n"
        f"Color RGB mediano en 13 zonas: {rgb[0]}, {rgb[1]}, {rgb[2]}.\n"
        f"Primer movimiento estimado en {s['start']:.2f} s del archivo.\n"
        f"Observación de color hasta {s['stop']:.2f} s del archivo.\n"
        "El T90 experimental se reserva para las pruebas simuladas."
    )


def main():
    parser = argparse.ArgumentParser()
    opt = parser.add_mutually_exclusive_group(required=True)
    opt.add_argument("--video", type=Path)
    opt.add_argument("--elegir", action="store_true")
    parser.add_argument("--tocar", action="store_true")
    args = parser.parse_args()
    if args.elegir:
        answer = subprocess.run(
            [
                "osascript",
                "-e",
                'POSIX path of (choose file with prompt "Capilar 69 · Elige un video vertical con el pulpejo descubierto al inicio")',
            ],
            capture_output=True,
            text=True,
        )
        if answer.returncode:
            return
        args.video = Path(answer.stdout.strip())
        option = subprocess.run(
            [
                "osascript",
                "-e",
                'button returned of (display dialog "¿Cómo ubicar el tejido antes de presionar?" buttons {"Cancelar","Tocar centro","Automático"} default button 3)',
            ],
            capture_output=True,
            text=True,
        )
        if option.returncode or option.stdout.strip() == "Cancelar":
            return
        args.tocar = option.stdout.strip() == "Tocar centro"
    torch.set_num_threads(3)
    try:
        t, x = decode(args.video.expanduser().resolve())
        touch = click(x[0]) if args.tocar else None
        if args.tocar and touch is None:
            return
        msg = result(t, x, Lector69(), touch)
    except ValueError as e:
        msg = str(e)
    msg = "Capilar 69 · Investigación local\n\n" + msg + "\n\nPrueba técnica sin validación clínica."
    print(msg)
    if args.elegir:
        subprocess.run(
            [
                "osascript",
                "-e",
                "display dialog "
                + json.dumps(msg, ensure_ascii=False)
                + ' buttons {"Cerrar"} default button 1',
            ]
        )


if __name__ == "__main__":
    main()
