"""Reto de manos distintas y video dorsal. No se conservan las imágenes."""

import argparse
from pathlib import Path

import cv2 as cv
import numpy as np
from banco241 import GRID as PIX
from banco241 import C, R
from fuentes230 import CENTER, RADIUS, clips

from cuadrantes248 import GRID, Reader248
from fuentes248 import pairs

cv.setNumThreads(1)
CASES = [
    "libre",
    "debil",
    "intenso",
    "brillo",
    "centroPiel",
    "centroGuante",
    "mediaPiel",
    "medioGuante",
    "bordePiel",
    "bordeGuante",
    "sustitucion",
    "contralateral",
    "cubierto",
]


def pose(photo, i, j):
    phase = j * 2 * np.pi / 8 + 0.18 * i + 0.33
    rng = np.random.default_rng(248300 + 64 * i + j)
    angle = float(rng.uniform(3, 13) * rng.choice([-1, 1]))
    m = cv.getRotationMatrix2D(
        tuple(map(float, C)), angle, float(rng.uniform(0.95, 1.055))
    )
    m[:, 2] += [9.0 * np.sin(phase), 6.5 * np.cos(phase)]

    def project(xy):
        return xy @ m[:, :2].T + m[:, 2]

    # La relajación local disminuye al alejarse del centro.
    amp = float(rng.uniform(0.03, 0.15))

    def relax(uv):
        return uv * (1 + amp * np.exp(-1.1 * np.square(uv).sum(-1))[..., None])

    grid = (PIX - C) / R
    field = (project(C + R * relax(grid)) - PIX).astype("f")
    inv = PIX.copy()
    for _ in range(10):
        inv = PIX - cv.remap(
            field, inv, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        )
    truth = project(C + R * relax(GRID))
    check = cv.remap(inv, truth[:, None].astype("f"), None, cv.INTER_LINEAR)[:, 0]
    if np.max(np.linalg.norm(check - C - R * GRID, axis=1)) > 0.09:
        raise ValueError("Proyección")
    img = cv.remap(photo, inv, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
    return img, truth, project(C), phase, (inv - C) / R


def masks(shape, center, r, phase, other):
    height, width = shape[:2]
    uv = (np.indices((height, width))[::-1].transpose(1, 2, 0) - center) / r
    x = uv @ [np.sin(phase), np.cos(phase)]
    y = uv @ [np.cos(phase), -np.sin(phase)]
    glove = [[176, 117, 74], [221, 225, 236], [63, 49, 75], [145, 93, 153]][
        int(100 * phase) % 4
    ]
    layer = np.rint(
        glove * (0.92 + 0.07 * np.cos(x * 1.4 + y * 0.8))[..., None]
    ).astype("u1")
    # Tapar el núcleo, después media superficie y finalmente un solo borde.
    center_mask = (x - 0.07) ** 2 + (y + 0.03) ** 2 < 0.33**2
    half = (x - 2.8) ** 2 + (y * 0.82) ** 2 < 2.85**2
    side = (x - 3.35) ** 2 + (y * 0.82) ** 2 < 2.85**2
    for cover in (center_mask, half, side):
        for material in (other, layer):
            yield cover, material
    yield np.ones((height, width), bool), layer


def metrics(r, truth, mask, rad, delta):
    out = np.full((4, 6), np.nan)
    hidden = cv.dilate(
        mask.astype("u1"), cv.getStructuringElement(cv.MORPH_ELLIPSE, (5, 5))
    )

    def hit(xy):
        return (
            cv.remap(hidden, xy[:, None].astype("f"), None, cv.INTER_NEAREST)[:, 0] > 0
        )

    covered = hit(truth) | hit(r.xy)
    for j in range(4):
        out[j, 0] = int(r.admitted[j])
        if not r.admitted[j]:
            continue
        keep = r.masks[j]
        errors = np.linalg.norm(r.xy - truth, axis=1) * 19.5 / rad
        out[j, 1:5] = [
            keep.sum(),
            covered[keep].sum(),
            np.median(errors[keep]),
            r.signal(j) - delta,
        ]
        value = r.signal(j, "verdeAzul")
        if value is not None:
            out[j, 5] = value - delta
    return out


def hybrid(sample, i, other):
    photo, opposite, _ = sample
    reader = Reader248(photo, C, [0, R])
    rows = np.full((8, len(CASES), 4, 6), np.nan)
    for j in range(8):
        img, truth, center, phase, uv = pose(photo, i, j)
        skin = (img.astype("f") / 255) ** 2.2
        radial = np.linalg.norm(uv, axis=2)
        spot = 0.16 * np.exp(
            -2.5 * ((uv[..., 0] - np.sin(phase)) ** 2 + (0.98 * uv[..., 1]) ** 2)
        )
        amps = np.clip((1.8 - radial) * 2, 0, 1)
        for k, d in enumerate((0.0, 0.04, 0.12, 0.04)):
            # Delta de ln verde conocido en las 25 posiciones materiales.
            clean = skin * np.exp(
                amps[..., None] * np.array([0.12 * d, d, -0.12 * d], "f")
            )
            if k == 3:
                clean += spot[..., None] * np.array([0.9, 1.0, 1.08], "f")
            a = np.rint(255 * np.clip(clean, 0, 1) ** (1 / 2.2)).astype("u1")
            rows[j, k] = metrics(
                reader.read(a), truth, np.zeros(img.shape[:2], bool), R, d
            )
        parts = list(masks(img.shape, center, R, phase, other))
        opaque = parts[-1][0]
        for k, (mask, layer) in enumerate(
            [*parts[:-1], (opaque, other), (opaque, opposite), parts[-1]], 4
        ):
            a = img.copy()
            a[mask] = np.roll(layer, j * 3, axis=1)[mask]
            rows[j, k] = metrics(reader.read(a), truth, mask, R, 0.0)
    return rows


def videos():
    seq = list(clips())
    c = (CENTER + 0.5) * 2 - 0.5
    r = 2 * RADIUS
    out = np.full((len(seq), 6, 9, 4, 4), np.nan)
    for i, s in enumerate(seq):
        reader = Reader248(s[0], c, [0, r])
        for j, img in enumerate(s[1:]):
            phase = 2 * np.pi * j / 6 + 0.24 * i
            motion = cv.getRotationMatrix2D(
                tuple(map(float, c)), 9.0 * np.sin(phase), 1.0
            )
            motion[:, 2] += [5.0 * np.cos(phase), 6.0 * np.sin(phase)]
            shifted = cv.warpAffine(
                img,
                motion,
                (img.shape[1], img.shape[0]),
                borderMode=cv.BORDER_REPLICATE,
            )
            other = seq[(i + 7) % len(seq)][j + 1]
            base = reader.read(img)
            rot = reader.read(shifted)

            def signals(a):
                z = np.full((4, 4), np.nan)
                for method in range(4):
                    z[method, 0] = a.admitted[method]
                    if a.admitted[method]:
                        z[method, 1:] = [
                            a.signal(method),
                            a.signal(method, "verdeAzul"),
                            a.masks[method].sum(),
                        ]
                return z

            out[i, j, 0] = signals(base)
            out[i, j, 1] = signals(rot)
            parts = list(masks(img.shape, c, r, phase, other))
            for n, (mask, layer) in enumerate(parts, 2):
                frame = img.copy()
                frame[mask] = layer[mask]
                out[i, j, n] = signals(reader.read(frame))
    # Conservar únicamente diferencias de estabilidad y decisiones.
    delta = out[:, :, 1, :, 1:3] - out[:, :, 0, :, 1:3]
    return {"delta": delta, "accept": out[..., 0].astype(bool)}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("modo", choices=["piloto", "prueba", "video"])
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    if args.modo == "video":
        data = videos()
    else:
        photos = list(pairs())
        assert len(photos) == 48
        group = photos[:12] if args.modo == "piloto" else photos[12:]
        rows = []
        for i, item in enumerate(group):
            rows.append(
                hybrid(
                    item,
                    i + (0 if args.modo == "piloto" else 12),
                    group[(i + 5) % len(group)][0],
                )
            )
            print(i + 1, end=" ", flush=True)
        data = {"scores": np.stack(rows), "same": np.array([a[2] for a in group])}
    np.savez_compressed(args.dest, **data)
