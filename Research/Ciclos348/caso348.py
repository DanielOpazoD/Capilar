"""Repetir la colisión y localizar la pérdida entre la cámara simulada y el archivo."""

import json
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import banco348 as sim

HAND = 28301155
SLOTS = (0, 4)
pipes = []


class Feed:
    def __init__(self):
        self.digest = sha256()
        self.frames = []

    def update(self, pixels):
        self.digest.update(pixels)
        self.frames.append(np.frombuffer(pixels, np.uint8).reshape(-1, 3))

    def hexdigest(self):
        return self.digest.hexdigest()


class Camera(sim.Camera):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if len(pipes) in SLOTS:
            self.feed["perfil"] = Feed()
        pipes.append(self)


def sweep(feeds, original):
    """Misma entrada y codificador, cambiar solo el CRF. Comparar lo decodificado."""
    measures = []
    for crf in (0, 14, 19, 22, 25, 28):
        clips = []
        rgb = []
        for i, frames in zip(SLOTS, feeds, strict=True):
            args = list(pipes[i].cmd[:-1])
            args[args.index("-crf") + 1] = str(crf)
            dest = sim.B / f"crf{crf}-{i}.mp4"
            with subprocess.Popen([*args, str(dest)], stdin=subprocess.PIPE) as enc:
                for frame in frames:
                    enc.stdin.write(frame.tobytes())
            assert enc.returncode == 0
            clips.append(dest.read_bytes())
            pixels = subprocess.check_output(
                [
                    args[0],
                    "-loglevel",
                    "error",
                    "-threads",
                    "1",
                    "-i",
                    str(dest),
                    "-f",
                    "rawvideo",
                    "-pix_fmt",
                    "rgb24",
                    "-",
                ]
            )
            rgb.append(np.frombuffer(pixels, np.uint8).reshape(len(frames), -1, 3))
            assert rgb[-1].shape[1:] == frames[0].shape
        if crf == 25:
            assert clips == original
        diff = np.any(rgb[0] != rgb[1], axis=2).sum(1)
        measures.append(
            {
                "crf": crf,
                "identical": clips[0] == clips[1],
                "frames": int((diff > 0).sum()),
                "pixels": int(diff.sum()),
            }
        )
    return measures


def audit(folder):
    src = sim.B
    sim.B = Path(folder)
    for name in ("clips", "meta"):
        (sim.B / name).mkdir()
    sim.Camera = Camera
    sim.init()
    sim.make(HAND)
    filename = f"meta/{HAND}.json"
    rows = json.loads((sim.B / filename).read_text())
    assert rows == json.loads((src / filename).read_text())
    data = []
    files = []
    feeds = []
    for i in SLOTS:
        r = rows[i]
        feed = pipes[i].feed["perfil"]
        feeds.append(feed.frames)
        path = f"clips/{r['key']}.mp4"
        video = (sim.B / path).read_bytes()
        assert video == (src / path).read_bytes()
        files.append(video)
        data.append(dict(r, feed=feed.hexdigest(), bytes=len(video)))
    assert files[0] == files[1] and data[0]["raw"] != data[1]["raw"]
    frames = []
    for j, (a, b) in enumerate(zip(*feeds, strict=True)):
        if not np.array_equal(a, b):
            d = abs(a.astype(int) - b)
            frames.append(
                {
                    "frame": j,
                    "seconds": round((j - pipes[0].start) / 30, 6),
                    "pixels": int(np.any(d, axis=1).sum()),
                    "max": int(d.max()),
                }
            )
    assert bool(frames) == (data[0]["feed"] != data[1]["feed"])
    print("Diferencias RGB antes del codificador", len(frames), frames[:1], frames[-1:])
    case = {
        "width": pipes[0].w,
        "height": pipes[0].h,
        "count": len(feeds[0]),
        "videos": data,
        "differentFrames": frames,
        "compression": sweep(feeds, files),
    }
    (sim.HERE / "Caso348.json").write_text(json.dumps(case, indent=2) + "\n")


if __name__ == "__main__":
    with TemporaryDirectory(dir=sim.B) as work:
        audit(work)
