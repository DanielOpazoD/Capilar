"""Comparar versiones de una misma secuencia. Ningún lector durante el render."""

import json, subprocess, sys, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "reto"))
import generar168 as g
from gemelos168 import twin

OUT = g.ROOT.parent / "codec"
variants = {
    "original": ("libx264", "yuv420p", 27),
    "crf18": ("libx264", "yuv420p", 18),
    "hevc10": ("libx265", "yuv420p10le", 22),
    "rgb0": ("libx264rgb", "rgb24", 0),
}


def encode(cmd, key, src, label, expected):
    codec, fmt, crf = variants[label]
    args = cmd.copy()
    args[args.index("-c:v") + 1] = codec
    args[args.index("-pix_fmt") + 1] = fmt
    args[args.index("-crf") + 1] = str(crf)
    if label == "hevc10":
        args.extend(
            [
                "-x265-params",
                "pools=none:frame-threads=1:log-level=error",
                "-tag:v",
                "hvc1",
            ]
        )
    path = OUT / label / (key + ".mp4")
    if label == "original":
        path = g.FOLDER / "clips" / path.name
    else:
        path.parent.mkdir(exist_ok=True, parents=True)
        subprocess.run([*args, str(path)], input=src.tobytes(), check=True)
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-threads",
            "1",
            "-i",
            str(path),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-threads",
            "1",
            "pipe:1",
        ]
    )
    decoded = np.frombuffer(raw, dtype="u1").reshape(src.shape)
    if label == "rgb0":
        np.testing.assert_array_equal(decoded, src)
    if label == "original":
        assert g.base.digest(path) == expected
    return decoded, dict(
        bytes=path.stat().st_size,
        sha=g.base.digest(path),
        rgbMAE=float(abs(decoded.astype("i2") - src).mean()),
    )


def work(seed):
    dest = OUT / (str(seed) + ".json")
    if dest.exists():
        return seed
    a = 2 * ((seed - g.SEEDS.start) % 4)
    rows = g.base.read(g.FOLDER / f"{seed}.json")[a : a + 2]
    capture = []
    info = twin(
        dict(seed=seed, slots=[a, a + 1], shaPair=[r["sha"] for r in rows]), capture
    )
    cmd = capture[0][0]
    w, h = map(int, cmd[cmd.index("-s") + 1].split("x"))
    raw = [np.stack(frames).reshape(info["frames"], h, w, 3) for _, frames in capture]
    out = dict(
        seed=seed,
        slot=a,
        keys=[r["key"] for r in rows],
        frames=len(raw[0]),
        rawDifferences=info["rawDifferentFrames"],
        variants={},
    )
    for label in ("original", "rgb0"):
        images, details = zip(
            *[encode(cmd, r["key"], im, label, r["sha"]) for r, im in zip(rows, raw)]
        )
        change = np.flatnonzero(np.any(images[0] != images[1], axis=(1, 2, 3)))
        earliest = (
            round((change[0] - info["onsetFrame"]) / 30, 4) if len(change) else None
        )
        out["variants"][label] = dict(
            details=details, different=len(change), first=earliest
        )
    dest.write_text(json.dumps(out))
    return seed


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    todo = list(g.SEEDS)
    with ProcessPoolExecutor(3, initializer=g.init) as pool:
        while todo:
            ready = [s for s in todo if (g.FOLDER / f"{s}.json").exists()]
            if not ready:
                time.sleep(5)
                continue
            for s in pool.map(work, ready):
                todo.remove(s)
                print(s, len(todo), flush=True)
    rows = [json.loads((OUT / f"{s}.json").read_text()) for s in g.SEEDS]
    (HERE / "r168/Codec.json").write_text(json.dumps(rows, indent=1) + "\n")
