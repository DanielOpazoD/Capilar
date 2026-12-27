"""Reabrir el borde de divergencia que el generador obtuvo por decodificación secuencial."""

import time

import cv2 as cv
import numpy as np

from gemelos257 import ROOT, STARTS, first_pixel, get, write


def measure(a, b):
    assert a.shape == b.shape and a.dtype == b.dtype == np.uint8
    d = a[..., ::-1].astype(np.int16) - b[..., ::-1].astype(np.int16)
    mask = np.any(d != 0, axis=2)
    if not mask.any():
        return None
    y, x, c = map(int, np.unravel_index(abs(d).argmax(), d.shape))
    return {
        "imageX": x,
        "imageY": y,
        "imageChannel": "RGB"[c],
        "imageDelta": int(d[y, x, c]),
        "changedPixels": int(mask.sum()),
    }


def boundary(path, k, n):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        assert (
            cap.isOpened()
            and cap.get(cv.CAP_PROP_FPS) == 30
            and cap.get(cv.CAP_PROP_FRAME_COUNT) == n
        )
        assert 0 < k <= n and cap.set(cv.CAP_PROP_POS_FRAMES, k - 1)
        result = []
        for index in (k - 1, k):
            ok, frame = cap.read()
            if index == n:
                assert not ok
                break
            assert ok and abs(cap.get(cv.CAP_PROP_POS_MSEC) / 1000 - index / 30) < 1e-8
            result.append(frame)
        return result
    finally:
        cap.release()


def process(name, arm, rows, report):
    out = []
    for slot in STARTS[name]:
        a, b = rows[slot : slot + 2]
        k = first_pixel(name, b, report)
        n = round(30 * a["start"]) + 301
        left, right = [
            boundary(arm / "clips" / (r["key"] + ".mp4"), k, n) for r in (a, b)
        ]
        assert np.array_equal(left[0], right[0])
        info = {"width": left[0].shape[1], "height": left[0].shape[0]}
        if k < n:
            observed = measure(left[1], right[1])
            assert observed
            info.update(observed)
        out.append({"files": [a["sha"], b["sha"]], "frame": k, "info": info})
    return out


def main():
    assert __debug__
    cv.setNumThreads(1)
    todo = []
    for root, name, arm, start, n in [
        (ROOT, "173", "prueba", 17100001, 48),
        (ROOT, "173", "testigo", 17100101, 48),
        (ROOT, "deriva", "reto", 17200001, 48),
        (ROOT, "estres", "reto", 17300001, 96),
        (ROOT / "confirmacion", "estres", "reto", 17400001, 48),
    ]:
        folder = root / "banco" / name
        (folder / "pixeles").mkdir(exist_ok=True, parents=True)
        todo.extend((name, folder, arm, seed) for seed in range(start, start + n))
    deadline = time.monotonic() + 7200
    count = 0
    while todo:
        assert time.monotonic() < deadline
        for task in todo.copy():
            name, folder, arm, seed = task
            file = f"{seed}.json"
            audit = folder / "audit" / file
            src = folder / arm / file
            if not src.exists() or (name == "estres" and not audit.exists()):
                continue
            fields = process(
                name, folder / arm, get(src), get(audit) if name == "estres" else None
            )
            write(folder / "pixeles" / file, fields)
            todo.remove(task)
            count += len(fields)
        print(count, len(todo), flush=True)
        if todo:
            time.sleep(8)
    assert count == 864


if __name__ == "__main__":
    main()
