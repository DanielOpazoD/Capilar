"""¿Transmite el códec información posterior al corte? Se comparan únicamente bytes observables."""

import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import cv2 as cv
import numpy as np

from lotes564 import HERE, TEST, WORK, fork


def compare(seed):
    folder = WORK / "bifurca/banco"
    rows = json.loads((folder / f"meta/{seed}.json").read_text())
    start = round(rows[0]["start"] * 30)
    split = start + fork(seed) * 30

    def get(j):
        return str(folder / "clips" / (rows[j]["key"] + ".mp4"))

    def encode(raw, crf, shape):
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-s",
            f"{shape[1]}x{shape[0]}",
            "-framerate",
            "30",
            "-i",
            "pipe:0",
            "-threads",
            "1",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            str(crf),
            "-preset",
            "veryfast",
            "-f",
            "h264",
            "pipe:1",
        ]
        return sha256(
            subprocess.run(cmd, input=raw, stdout=subprocess.PIPE, check=True).stdout
        ).hexdigest()

    changes = []
    for k in range(3):
        p, q = [
            cv.VideoCapture(get(j), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
            for j in (k, k + 3)
        ]
        first = None
        frames = [bytearray(), bytearray()]
        try:
            for i in range(start + 301):
                ok, x = p.read()
                yes, y = q.read()
                assert ok and yes and x.shape == y.shape and x.shape[2] == 3
                if k == 0 and i <= split:
                    frames[0].extend(x.tobytes())
                    frames[1].extend(y.tobytes())
                if not np.array_equal(x, y) and first is None:
                    first = i - start
                    if i >= split:
                        break
        finally:
            p.release()
            q.release()
        if k == 0:
            truncated = [
                encode(frames[0], j, x.shape) == encode(frames[1], j, y.shape)
                for j in (18, 28)
            ]
        changes.append(first)
    return dict(
        seed=seed,
        corte=fork(seed),
        primeraDiferencia=changes,
        igualesTruncandoAntes=truncated,
    )


if __name__ == "__main__":
    s, n = TEST["bifurca"]
    with ProcessPoolExecutor(3) as pool:
        out = list(pool.map(compare, range(s, s + n)))
    (HERE / "Prefijos567.json").write_text(json.dumps(out, indent=2) + "\n")
    print(len(out), sum(all(q["igualesTruncandoAntes"]) for q in out))
