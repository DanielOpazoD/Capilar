"""Recrear la mano indistinguible en un directorio temporal y aislar la codificación."""

import contextlib
import hashlib
import io
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parent


def compare(a, b, ts):
    assert a.shape == b.shape and len(a) == len(ts)
    changed = np.max(cv.absdiff(a.reshape(len(ts), -1), b.reshape(len(ts), -1)), axis=1)
    idx = np.flatnonzero(changed)
    return {
        "frames": len(ts),
        "different": len(idx),
        "first": float(ts[idx[0]]) if len(idx) else None,
        "max": int(changed.max()),
        "mean": cv.norm(a.reshape(len(ts), -1), b.reshape(len(ts), -1), cv.NORM_L1)
        / a.size,
    }


def test(work):
    import banco69

    import banco317 as bank

    proof = json.loads((ROOT / "Identidad317.json").read_text())["proofs"][0]
    seed = int(proof["seed"])
    assert seed == 26606059
    bank.init("frontera")
    g = bank.g.base
    buffer = []

    @contextlib.contextmanager
    def capture(cmd, stdin):
        assert (
            stdin == subprocess.PIPE
            and cmd[0] == "ffmpeg"
            and cmd[-1].startswith(str(work))
        )
        stream = io.BytesIO()
        yield SimpleNamespace(stdin=stream, returncode=0)
        buffer.append((cmd, stream.getvalue()))

    curves = []
    with patch.object(
        banco69, "subprocess", SimpleNamespace(Popen=capture, PIPE=subprocess.PIPE)
    ):
        for j, (r, h, _, _) in enumerate(g.series(g.NAME, seed)):
            if j >= 2:
                break
            assert r["key"] == proof[("event", "control")[j]]
            if j == 0:
                h.baseMaps = {}
            camera = g.sim.Shade(r, h)
            camera.refine = True
            dest = work / (r["key"] + ".mp4")
            dest.touch()
            g.paint(h, r, work, camera, g.sim.fields)
            ts = np.arange(-round(r["start"] * 30), 301) / 30
            curves.append(g.sim.fields(h, r, ts)[3])
    assert len(buffer) == 2
    width, height = map(int, buffer[0][0][buffer[0][0].index("-s") + 1].split("x"))
    shape = (len(ts), height, width, 3)
    rgb = [np.frombuffer(data, np.uint8).reshape(shape) for cmd, data in buffer]
    fork = int(np.flatnonzero(abs(curves[0] - curves[1]) > 1e-11)[0])
    result = {
        "seed": seed,
        "width": width,
        "height": height,
        "fork": float(ts[fork]),
        "curvesMax": [float(1 - np.min(d)) for d in curves],
        "before": compare(*rgb, ts),
        "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True)
        .splitlines()[0]
        .split(" Copyright")[0],
        "levels": {},
    }
    for crf in [0, 14, 18, 21, 24, 27, 30]:
        arrays = []
        hashes = []
        for original, data in buffer:
            cmd = original.copy()
            cmd[cmd.index("-crf") + 1] = str(crf)
            subprocess.run(cmd, input=data, check=True, timeout=45)
            hashes.append(hashlib.sha256(Path(cmd[-1]).read_bytes()).hexdigest())
            stream = cv.VideoCapture(cmd[-1])
            out = []
            while True:
                ok, frame = stream.read()
                if not ok:
                    break
                out.append(frame)
            stream.release()
            arrays.append(np.stack(out))
        result["levels"][crf] = compare(*arrays, ts) | {"hashes": hashes}
        if crf == 27:
            assert hashes == [proof["sha256"]] * 2
    print(result["before"], {k: v["different"] for k, v in result["levels"].items()})
    (ROOT / "Compresion317.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    with TemporaryDirectory() as td:
        test(Path(td))
