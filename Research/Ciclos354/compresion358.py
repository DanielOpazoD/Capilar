"""Control posterior con idénticos bytes RGB y barrido de CRF en las colisiones."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from caso348 import Feed

import banco354 as sim
from reserva358 import REPLAY, activate

SEED = 28406014
LIGHTS = ("estable", "inversa")
SLOTS = (0, 2)


def difference(pair):
    a, b = pair
    assert a.shape == b.shape
    changes = np.any(a != b, axis=2).sum(axis=1)
    return {
        "frames": int(np.sum(changes > 0)),
        "pixels": int(changes.sum()),
        "first": int(np.argmax(changes > 0)) if changes.any() else None,
        "max": int(np.max(np.abs(np.subtract(a, b, dtype=np.int16)))),
    }


def sweep(pipes, light):
    pair = [np.stack(p.feed[light].frames) for p in pipes]
    originals = [p.paths[light].read_bytes() for p in pipes]
    before = difference(pair)
    assert before["pixels"] and originals[0] == originals[1]
    results = []
    for crf in (0, 14, 19, 22, 25, 28):
        video, rgb = [], []
        for slot, pipe, raw in zip(SLOTS, pipes, pair, strict=True):
            cmd = list(pipe.cmd[:-1])
            cmd[cmd.index("-crf") + 1] = str(crf)
            path = sim.B / f"{light}-{crf}-{slot}.mp4"
            subprocess.run([*cmd, str(path)], input=raw.tobytes(), check=True)
            video.append(path.read_bytes())
            data = subprocess.check_output(
                [
                    cmd[0],
                    "-loglevel",
                    "error",
                    "-threads",
                    "1",
                    "-i",
                    str(path),
                    "-f",
                    "rawvideo",
                    "-pix_fmt",
                    "rgb24",
                    "-",
                ]
            )
            rgb.append(np.frombuffer(data, np.uint8).reshape(raw.shape))
        if crf == 28:
            assert video == originals
        stats = difference(rgb)
        results.append(dict(stats, crf=crf, identical=video[0] == video[1]))
        print(light, results[-1], flush=True)
    return {"before": before, "encoded": results}


def render(folder):
    pipes = []

    class Camera(sim.Camera):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            if len(pipes) in SLOTS:
                for light in LIGHTS:
                    self.feed[light] = Feed()
            pipes.append(self)

    for sub in ("meta", "clips"):
        (folder / sub).mkdir()
    with patch.object(sim, "B", folder), patch.object(sim, "Camera", Camera):
        sim.init()
        sim.make(SEED)
        source = f"meta/{SEED}.json"
        assert json.loads((folder / source).read_text()) == json.loads(
            (REPLAY / source).read_text()
        )
        selected = [pipes[j] for j in SLOTS]
        for p in selected:
            for light in LIGHTS:
                path = p.paths[light]
                assert path.read_bytes() == (REPLAY / "clips" / path.name).read_bytes()
        result = {
            "seed": SEED,
            "fps": 30,
            "start": pipes[0].start,
            "width": pipes[0].w,
            "height": pipes[0].h,
            "frames": pipes[0].index,
            "lights": {k: sweep(selected, k) for k in LIGHTS},
        }
        (sim.HERE / "Compresion358.json").write_text(
            json.dumps(result, indent=2) + "\n"
        )


if __name__ == "__main__":
    activate()
    with TemporaryDirectory(dir=REPLAY) as folder:
        render(Path(folder))
