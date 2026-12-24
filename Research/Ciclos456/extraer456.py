"""Medias por fotograma del centro rastreado en las películas de desarrollo 454."""

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BANK = HERE.parents[1] / "build/ciclos450/banco"
WORK = HERE.parents[1] / "build/ciclos456/curvas"


def sample(frames, clock, centers, release):
    import cv2 as cv

    if centers.shape != (39, 2) or not np.isfinite(centers).all():
        raise ValueError("Trayectoria no válida")
    source = np.array([48, 80])
    coarse = 0.50 + 0.25 * np.arange(38)
    rel = clock - release
    xy = np.column_stack([np.interp(rel, coarse, p) for p in centers[1:].T])
    ys = []
    for center, frame in zip(xy, frames, strict=True):
        h, w = frame.shape[:2]
        pos = (center + 0.5) * [w, h] / source - 0.5
        if np.min(pos) < 3 or np.min([w, h] - pos) < 4:
            raise ValueError("Parche sale de imagen")
        block = cv.getRectSubPix(frame, (7, 7), tuple(pos), patchType=cv.CV_32F)
        ys.append(block.mean(axis=(0, 1), dtype="f8")[::-1])
    return np.array(ys)


def extract(row):
    import cv2 as cv

    path = BANK / "clips" / (row["key"] + ".mp4")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    if sha != row["sha"]:
        raise ValueError("Película alterada")
    with np.load(
        BANK / "fotos" / path.with_suffix(".npz").name, allow_pickle=False
    ) as pack:
        if pack["sha"].item() != sha:
            raise ValueError("Seguimiento ajeno al video")
        centers = pack["center"].astype("f8")
        release = pack["start"].item()
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    frames = []
    stamps = []
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            stamp = cap.get(cv.CAP_PROP_POS_MSEC) * 0.001
            if stamp < release + 0.46 - 1e-7 or stamp > release + 10 + 1e-7:
                continue
            frames.append(frame)
            stamps.append(stamp)
    finally:
        cap.release()
    clock = np.asarray(stamps)
    if not (len(clock) >= 280 and np.allclose(np.diff(clock), 1 / 30, atol=1e-5)):
        raise ValueError("Muestreo temporal irregular")
    return {
        "key": row["key"],
        "sha": sha,
        "start": release,
        "shape": list(frames[0].shape),
        "seconds": (clock - release).tolist(),
        "RGB": sample(frames, clock, centers, release).tolist(),
    }


def development():
    for seed in range(31016001, 31016017):
        records = json.loads((BANK / f"meta/{seed}.json").read_text())
        if len(records) != 9 or not all(r["seed"] == seed for r in records):
            raise ValueError("Solo se admite desarrollo 454")
        yield from records


def main():
    import cv2 as cv

    cv.setNumThreads(1)
    WORK.mkdir(exist_ok=True, parents=True)
    rows = []
    for i, r in enumerate(development()):
        rows.append(extract(r))
        if (i + 1) % 18 == 0:
            print(i + 1, flush=True)
    (WORK / "colores456.json").write_text(json.dumps(rows, allow_nan=False))


if __name__ == "__main__":
    main()
