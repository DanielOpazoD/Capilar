"""Parejas probables de manos opuestas. Solo fotografías palmares del grupo train."""

import cv2 as cv
import numpy as np
from bandas64 import PHOTO, ROOT, band, frame, training

cv.setNumThreads(1)


def side(poses, file):
    keys = [file + "-" + str(i) for i in range(2, 6)]
    if not all(key in poses for key in keys):
        return None
    # La proyección transversal de la secuencia índice → meñique
    # cambia de signo al observar la palma opuesta en la misma convención.
    points = np.array([poses[k] for k in keys])
    axes = points[:, 1] - points[:, 0]
    unit = axes / np.maximum(1.0e-7, np.linalg.norm(axes, axis=1, keepdims=True))
    axis = unit.mean(0)
    if np.min(unit @ axis) < 0.65:
        return None
    lateral = np.array([axis[1], -axis[0]])
    delta = np.diff(points @ lateral, axis=0).ravel()
    if np.all(delta > 0.007):
        return 1
    if np.all(delta < -0.007):
        return -1
    return None


def extract(poses, name):
    f = PHOTO / "inputs" / name.split("-")[0]
    img = cv.imread(str(f))
    b, g, r = img.astype("i2").transpose(2, 0, 1)
    mask = cv.morphologyEx(
        ((r - g > 8) & (r - b > 10) & (g > 20)).astype("f"),
        cv.MORPH_CLOSE,
        np.ones((3, 1), "u1"),
    )
    ends = poses[name] * [img.shape[1], img.shape[0]]
    geo = frame(mask, *ends)
    if geo is None or geo[2] < 24:
        return None
    good = band(mask, *geo, 48, 0.5, 1.85, 0.32)
    if (good > 0.5).mean() < 0.98:
        return None
    return band(img, *geo, 96, 1.0, 2.5)


def pairs():
    info, poses, groups = training()
    with np.load(ROOT / "fotos.npz", allow_pickle=False) as f:
        prior = f["frames"]
    rng = np.random.default_rng(64040)
    assert len(prior) == len(groups) == 70
    for i, person in enumerate(rng.permutation(sorted(groups))):
        names = rng.permutation(sorted(groups[person]))

        def valid(name, person=person):
            item = info[name.split("-")[0]]
            assert item["set"] == "train" and item["group"] == person
            return extract(poses, name)

        for name in names:
            original = valid(name)
            if original is None:
                continue
            assert np.array_equal(original, prior[i])
            break
        else:
            raise ValueError("No se pudo verificar el recorte anterior.")
        file, old_digit = name.split("-")
        old_side = side(poses, file)
        if old_side is None:
            continue
        choices = [n for n in names if side(poses, n.split("-")[0]) == -old_side]
        for candidate in sorted(choices, key=lambda n: n.split("-")[1] != old_digit):
            image = valid(candidate)
            if image is None:
                continue
            assert not np.array_equal(image, original)
            yield image[:215], original[:215], candidate.split("-")[1] == old_digit
            break


if __name__ == "__main__":
    photos = list(pairs())
    print("Recortes opuestos", len(photos), "mismo dedo", sum(x[-1] for x in photos))
