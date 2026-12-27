"""Textura sin fondo en coordenadas de dedo. No circulan fotos fuera del equipo."""

import json
import os
from collections import defaultdict
from pathlib import Path

import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r64"
OUT = HERE.parents[2] / "outputs/Capilar-64"
PHOTO = Path(os.getenv("FOTOS64", HERE.parents[2] / "work/c215/Capilar/build"))
cv.setNumThreads(1)


def save(file, data):
    file.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def band(img, tip, vec, D, px=64, w=1.0, h=2.5, top=0.0):
    v = np.asarray(vec) / np.linalg.norm(vec)
    u = np.array([v[1], -v[0]])
    y, x = np.indices((round(h * px), round(w * px)), dtype="f")
    xy = tip + D * (
        ((x + 0.5) / px - w / 2.0)[..., None] * u + ((y + 0.5) / px + top)[..., None] * v
    )
    return cv.remap(img, xy.astype("f"), None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)


def frame(mask, tip, end):
    # Ajustar punta y diámetro con ambas paredes, independientemente del contraste de los surcos.
    length = np.linalg.norm(end - tip)
    v = (end - tip) / length
    u = np.array([v[1], -v[0]])
    m = band(mask, tip, v, length, 100, 2.4, 2.5, -0.68) > 0.5
    a = 120 - np.argmax(~m[:, 119::-1], axis=1)
    b = 120 + np.argmax(~m[:, 120:], axis=1)
    w = (b - a)[80:123]
    sel = (w > 36) & (w < 122) & m[80:123, 120]
    if sel.sum() < 26:
        return
    d = np.median(w[sel])
    mid = np.median(((a + b) * 0.5)[80:123][sel])
    if np.std(w[sel]) > 0.13 * d or abs(mid - 120) > 0.24 * d:
        return
    outside = np.flatnonzero(~m[:86, round(mid)])
    if not len(outside) or outside[-1] < 10 or outside[-1] > 79:
        return
    origin = tip + ((mid - 120) * u + (outside[-1] + 1 - 68) * v) * length * 0.01
    return origin, v, float(d * length / 100)


def training():
    # Solo la lista blanca del subconjunto train de la colección anatómica. Se excluyen validación y prueba.
    info = {
        r["file"]: r for r in json.loads((PHOTO / "real.json").read_text()) if r["set"] == "train"
    }
    poses = {}
    for line in (PHOTO / "pose.txt").read_text().splitlines():
        file, digit, *xy, conf = line.split()
        if file in info:
            poses[file + "-" + digit] = np.asarray(xy, float).reshape(2, 2)
    with np.load(PHOTO / "patches.npz", allow_pickle=False) as f:
        ix = np.flatnonzero(f["split"] == "train")
        names = f["name"][ix]
    by_person = defaultdict(list)
    for n in names:
        who = info[n.split("-")[0]]["group"]
        by_person[who].append(str(n))
    assert len(by_person) == 70 and len(names) == 1793
    return info, poses, by_person


def photos():
    info, poses, groups = training()
    rng = np.random.default_rng(64040)
    for person in rng.permutation(sorted(groups)):
        for name in rng.permutation(sorted(groups[person])):
            f = PHOTO / "inputs" / name.split("-")[0]
            assert info[f.name]["set"] == "train"
            assert f.is_file() and info[f.name]["group"] == person and person >= 25
            img = cv.imread(str(f))
            b, g, r = img.astype("i2").transpose(2, 0, 1)
            mask = cv.morphologyEx(
                ((r - g > 8) & (r - b > 10) & (g > 20)).astype("f"),
                cv.MORPH_CLOSE,
                np.ones((3, 1), "u1"),
            )
            ends = poses[name] * [img.shape[1], img.shape[0]]
            geo = frame(mask, *ends)
            if geo is None:
                continue
            origin, v, d = geo
            if d < 24:
                continue
            good = band(mask, *geo, 48, 0.5, 1.85, 0.32)
            if (good > 0.5).mean() < 0.98:
                continue
            yield band(img, *geo, 96, 1.0, 2.5), d, int(name[-1])
            break


def resample(img, px):
    return cv.resize(img, (px, round(2.5 * px)), interpolation=cv.INTER_AREA)


def sheet(imgs, first=0):
    # Escala lateral en cuartos de diámetro. Referencia visual de investigación local.
    cells = []
    for k, img in enumerate(imgs):
        p = img[48:216, :, :].copy()
        tile = np.full((190, 120, 3), 240, "u1")
        tile[:168, 0:96] = p
        for y in range(24, 168, 24):
            cv.line(tile, (93, y), (100, y), (20, 20, 20))
            cv.putText(tile, str(y // 24 + 2), (101, y + 4), 0, 0.34, (25, 25, 25), 1, cv.LINE_AA)
        cv.putText(tile, str(first + k), (24, 184), 0, 0.47, (35, 45, 50), 1, cv.LINE_AA)
        cells.append(tile)
    return np.vstack([np.hstack(cells[k : k + 10]) for k in range(0, len(cells), 10)])


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True, parents=True)
    photoset = list(photos())
    frames, d, digits = map(np.array, zip(*photoset))
    print(len(d), np.percentile(d, [0, 25, 50, 75, 100]))
    np.savez(ROOT / "fotos.npz", frames=frames, d=d, digit=digits)
    if len(d) == 70:
        for first, last in [(0, 30), (30, 70)]:
            cv.imwrite(str(ROOT / f"lectura{first}.jpg"), sheet(frames[first:last], first))
