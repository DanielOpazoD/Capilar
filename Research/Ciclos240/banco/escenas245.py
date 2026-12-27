"""Comprobar la primera imagen que recibe el rastreador y el reloj del contenedor."""

from collections import Counter
from hashlib import sha256
from pathlib import Path

import cv2 as cv
from prefijos import get, write

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[2] / "build"
GROUPS = ("173/prueba", "173/testigo", "deriva/reto", "estres/reto")


def first(path, row):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        ok, frame = cap.read()
        assert ok and frame is not None
        h, w = frame.shape[:2]
        assert w * 16 == h * 9 and cap.get(cv.CAP_PROP_POS_MSEC) == 0
        fps = cap.get(cv.CAP_PROP_FPS)
        count = cap.get(cv.CAP_PROP_FRAME_COUNT)
        assert fps == row["fps"] == 30
        assert abs((count - 1) / fps - row["start"] - 10) < 1e-8
        image = cv.resize(frame, (48, 80), interpolation=cv.INTER_AREA)
        return sha256(image.tobytes()).hexdigest(), f"{w}x{h}"
    finally:
        cap.release()


def scan(base, by_seed, by_image, expected):
    resolutions = Counter()
    hands = set()
    for folder in GROUPS:
        arm = base / folder
        for path in sorted(arm.glob("*.json")):
            for row in get(path):
                seed = row["seed"]
                assert path.stem == str(seed)
                digest, size = first(arm / "clips" / (row["key"] + ".mp4"), row)
                assert by_seed.setdefault(seed, digest) == digest
                assert by_image.setdefault(digest, seed) == seed
                resolutions[size] += 1
                hands.add(seed)
    assert (len(hands), sum(resolutions.values())) == expected
    signatures = "".join(sorted(by_seed[s] for s in hands))
    return {
        "hands": len(hands),
        "resolution": dict(sorted(resolutions.items())),
        "distinctFirstFrames": len({by_seed[s] for s in hands}),
        "firstFramesSHA256": sha256(signatures.encode("ascii")).hexdigest(),
    }


def main():
    assert __debug__
    cv.setNumThreads(1)
    by_seed = {}
    by_image = {}
    summary = {}
    for label, source, expected in [
        ("239", "ciclos234/banco", (240, 1920)),
        ("extra239", "ciclos234/extra", (64, 576)),
        ("245", "ciclos240/banco", (240, 1920)),
    ]:
        summary[label] = scan(BUILD / source, by_seed, by_image, expected)
    assert len(by_seed) == len(by_image) == 544
    write(HERE / "Escenas.json", summary)
    print("544 inicios diferentes en 4416 videos, verificados a 48 por 80 píxeles")


if __name__ == "__main__":
    main()
