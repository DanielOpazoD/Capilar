"""Comparar traslación entera y subpíxel, deformación y recodificación idéntica."""

import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np
from trayectoria306 import trace

BASE = Path(__file__).resolve().parents[2] / "build/ciclos306"
DEST = BASE / "mecanica"
MODES = ("neutra", "entera", "fraccion", "deforma")


def shift(shape, rel, plan, mode):
    if mode not in MODES:
        raise ValueError(mode)
    h, w = shape
    z = max(0.0, rel - plan["cameraStart"])
    u, v = np.meshgrid(np.arange(w, dtype="f"), np.arange(h, dtype="f"))
    if mode == "neutra" or z == 0:
        return u, v
    phase = 2 * np.pi * z / plan["motionPeriod"] + plan["motionPhase"]
    amp = (1 - np.exp(-z / 0.34)) * plan["drift"] * (w / 90)
    dx, dy = amp * np.sin(0.89 * phase), 0.7 * amp * np.cos(1.21 * phase)
    if mode == "entera":
        dx, dy = np.rint(dx), np.rint(dy)
    if mode == "deforma":
        # Onda no rígida sobre la misma traslación, sin consultar la posición de la mano.
        dx = dx + amp * 0.25 * np.sin(phase + v * 11 / h)
        dy = dy + amp * 0.13 * np.cos(phase + u * 8 / w)
    return (u - dx).astype("f"), (v - dy).astype("f")


def copies(paths, src, row):
    cap = cv.VideoCapture(str(src))
    w, h = [
        int(cap.get(f)) for f in (cv.CAP_PROP_FRAME_WIDTH, cv.CAP_PROP_FRAME_HEIGHT)
    ]
    assert w > 0 and h > 0 and cap.get(cv.CAP_PROP_FPS) == 30
    writers = {}
    try:
        for mode, path in paths.items():
            args = [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-threads",
                "1",
                "-f",
                "rawvideo",
                "-pixel_format",
                "bgr24",
                "-s",
                f"{w}x{h}",
                "-r",
                "30",
                "-i",
                "pipe:0",
                "-an",
                "-filter_threads",
                "1",
                "-pix_fmt",
                "yuv420p",
                "-threads",
                "1",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "14",
                "-tune",
                "zerolatency",
                str(path),
            ]
            writers[mode] = subprocess.Popen(args, stdin=subprocess.PIPE)
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            rel = i / 30 - row["start"]
            for mode, writer in writers.items():
                if rel <= 0 or mode == "neutra":
                    rendered = frame
                else:
                    coord = shift((h, w), rel, row["schedule90"], mode)
                    rendered = cv.remap(
                        frame, *coord, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
                    )
                writer.stdin.write(rendered.tobytes())
            i += 1
        assert i > 300
    finally:
        cap.release()
        for writer in writers.values():
            writer.stdin.close()
        assert all(code == 0 for code in [w.wait() for w in writers.values()])


def jobs():
    # Los dos bancos aportan tres manos por combinación de cámara y contraste.
    for group, first in (("examen", 26100001), ("confirmacion", 26200001)):
        for block in range(4):
            for j in range(3):
                yield group, first + 12 * block + j


def work(job):
    import local142
    from functools import lru_cache
    from unittest.mock import patch
    from optica305 import extract
    from trayectoria306 import sample
    import torch

    cv.setNumThreads(1)
    torch.set_num_threads(1)
    group, seed = job
    root = BASE / group / "reto"
    import time

    until = time.monotonic() + 3000
    while not (root / f"{seed}.json").is_file():
        if time.monotonic() > until:
            raise TimeoutError(seed)
        time.sleep(3)
    items = json.loads((root / f"{seed}.json").read_text())
    for row in items[:2]:
        key = row["key"]
        src = root / "clips" / (key + ".mp4")
        targets = {mode: DEST / f"{key}-{mode}.npz" for mode in MODES}
        todo = {m: d for m, d in targets.items() if not d.exists()}
        if todo:
            with TemporaryDirectory(dir=DEST) as td:
                paths = {m: Path(td) / (m + ".mp4") for m in todo}
                copies(paths, src, row)
                for mode, path in paths.items():
                    with (
                        trace() as log,
                        patch.object(
                            local142, "registered", lru_cache(1)(local142.registered)
                        ),
                    ):
                        a = extract(path)
                    save(todo[mode], a)
                    save(DEST / f"{key}-{mode}.trace", log)
    for row in (items[0], items[1], items[4], items[5]):
        dst = DEST / (row["key"] + ".trace")
        if not dst.exists():
            data = sample(root / "clips" / (row["key"] + ".mp4"))
            save(dst, data or {})
    return seed


def save(path, data):
    t = path.with_suffix(path.suffix + ".tmp")
    with t.open("wb") as f:
        np.savez(f, **data)
    t.replace(path)


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    with ProcessPoolExecutor(5) as pool:
        for i, seed in enumerate(pool.map(work, jobs())):
            print(i + 1, seed, flush=True)
