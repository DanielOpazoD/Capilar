"""Estadística local de falanges. Único objeto de calibración que puede salir del Mac."""

import hashlib
from pathlib import Path

import cv2 as cv
import numpy as np
import torch
from anatomia64 import GUIDE, find
from bandas64 import PHOTO, band, frame, resample, save, training
from bandas64 import ROOT as OLD

from generar65 import LEVELS, descriptor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r65"
OUT = HERE.parents[2] / "outputs/Capilar-65"


def signature(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cap_depth(mask):
    # Ancho del casquete a varias distancias de la punta en unidades D.
    y = np.array([0.09, 0.14, 0.19, 0.24, 0.29, 0.34, 0.39, 0.44, 0.49])
    x = mask[np.floor(y * 96).astype(int)] > 0.5
    i = x.shape[1] // 2
    left = np.argmax(~x[:, i - 1 :: -1], 1)
    right = np.argmax(~x[:, i:], 1)
    widths = (left + right) / 96.0
    # Ajuste robusto del parámetro longitudinal de la elipse, condicionado al ancho medido.
    a = np.linspace(0.38, 0.95, 115)
    predicted = np.sqrt(1.0 - np.maximum(1.0 - y[:, None] / a, 0.0) ** 2)
    err = np.median(np.abs(predicted - widths[:, None]), 0)
    return float(a[err.argmin()]), float(err.min()), widths


def masks():
    # Reproducir la selección original, sin reordenar ni pasar datos de prueba al ajuste.
    info, poses, groups = training()
    rng = np.random.default_rng(64040)
    source = np.load(OLD / "fotos.npz")["frames"]
    records = []
    for j, person in enumerate(rng.permutation(sorted(groups))):
        for name in rng.permutation(sorted(groups[person])):
            f = PHOTO / "inputs" / name.split("-")[0]
            assert info[f.name]["set"] == "train" and info[f.name]["group"] == person and person >= 25
            im = cv.imread(str(f))
            b, g, r = im.astype("i2").transpose(2, 0, 1)
            mask = cv.morphologyEx(
                ((r - g > 8) & (r - b > 10) & (g > 20)).astype("f"), cv.MORPH_CLOSE, np.ones((3, 1), "u1")
            )
            geo = frame(mask, *(poses[name] * [im.shape[1], im.shape[0]]))
            if geo is None or geo[2] < 24:
                continue
            if (band(mask, *geo, 48, 0.5, 1.85, 0.32) > 0.5).mean() < 0.98:
                continue
            np.testing.assert_array_equal(source[j], band(im, *geo, 96, 1.0, 2.5))
            depth, residual, width = cap_depth(band(mask, *geo, 96, 1.5, 2.5))
            records.append((depth, residual, *width))
            break
        assert len(records) == j + 1
    assert len(records) == 70 and len(groups) == 70
    return source, np.array(records)


def calibrate():
    torch.set_num_threads(1)
    images, profiles = masks()
    np.save(ROOT / "contornos.npy", profiles)
    a = np.stack([resample(i, 24)[..., 1] for i in images[:30]])
    target = descriptor(torch.tensor(a, dtype=torch.float32) / 160.0).numpy()

    def quant(x):
        return np.round(np.quantile(x, LEVELS, axis=0), 5).tolist()

    # Referencia de posición manual de los 30 de desarrollo. El ancho de la banda se estima aparte.
    guide = np.asarray(GUIDE, float) / 96.0 + 0.5
    detected = np.array([find(resample(i, 32)) for i in images[:30]])
    accepted = np.isfinite(guide) & (detected[:, 1] >= 1.8) & (abs(guide - detected[:, 0]) <= 0.12)
    widths = []
    for im, (v, c) in zip(images[:30][accepted], detected[accepted]):
        y = round(v * 96)
        g = im[:, 34:62, 1].mean(1)
        m = y - 4 + g[y - 4 : y + 5].argmin()
        half = 0.5 * (g[m] + min(g[m - 10], g[m + 10]))
        widths.append(np.sum(g[m - 8 : m + 9] <= half) / 96.0)
    data = dict(
        version=65,
        subjects=30,
        cap=quant(profiles[:30, 0]),
        fold=quant(guide[np.isfinite(guide)]),
        width=quant(widths),
        descriptor=quant(target),
    )
    save(ROOT / "estadisticas.json", data)
    print(
        "Ajuste",
        data["subjects"],
        len(widths),
        "cap",
        data["cap"],
        "posición",
        data["fold"],
        "anchura",
        data["width"],
    )
    print("Medianas", data["descriptor"][2])


if __name__ == "__main__":
    calibrate()
