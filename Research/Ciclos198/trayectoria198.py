"""Auditoría local de las ventanas de una sola película, sin exponer imágenes."""

import argparse
import csv
from pathlib import Path
import numpy as np
import torch
from atlas181 import detail
from datos186 import transform
from hazard200 import features, load
from registro.causal198 import obtener, CLOSE
from sello202 import verify


@torch.inference_mode()
def inspect(path):
    verify()
    raw, start = obtener(path)
    if raw is None:
        return None
    x = transform(detail(raw[None]))
    f = features(torch.from_numpy(x))
    logits = load()(f)[0]
    h = logits.sigmoid().numpy()
    cumulative = (-torch.nn.functional.softplus(logits)).cumsum(0).expm1().neg().numpy()
    c = f[0, :, 0].numpy()
    grad = f[0, :, 5].numpy() / 10
    dispersion = f[0, :, 3].numpy()
    assert np.isfinite(cumulative).all() and np.all(np.diff(cumulative) >= 0)
    return np.column_stack([CLOSE + start, CLOSE, c, grad, dispersion, h, cumulative])


def export(path, output):
    data = inspect(path)
    if data is None:
        return False
    # No sobrescribir un CSV previo ni escribir nombres o rutas del video.
    with output.open("x", encoding="utf-8-sig", newline="") as stream:
        w = csv.writer(stream, delimiter=";", lineterminator="\n")
        w.writerow(
            [
                "Cierre en el video (s)",
                "Desde la retirada estimada (s)",
                "Contraste verde menos rojo",
                "Momento espacial medio",
                "Dispersión entre zonas",
                "Riesgo de cruce por ventana",
                "Probabilidad acumulada",
            ]
        )
        for values in data:
            w.writerow([f"{v:.8f}".replace(".", ",") for v in values])
    return True


if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description="Inspeccionar el registro de 198 y el riesgo de 200. Solo investigación."
    )
    p.add_argument("video", type=Path)
    p.add_argument("csv", type=Path)
    args = p.parse_args()
    if not args.video.is_file():
        p.error("Falta el archivo de video")
    if args.csv.suffix.lower() != ".csv" or args.csv.exists():
        p.error("Indica una ruta CSV nueva")
    print(
        "Investigación · 38 ventanas guardadas"
        if export(args.video, args.csv)
        else "Sin perfil utilizable"
    )
