"""Diagnóstico posterior a la auditoría. Recodifica exactamente los mismos RGB."""

import json
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import generar108 as g
from gemelos108 import twin

VARIANTS = [("libx264", "yuv420p", crf) for crf in (18, 23, 27, 32, 0)] + [
    ("libx264rgb", "rgb24", 0)
]


def compare(a, b):
    assert a.shape == b.shape and a.ndim == 4 and a.shape[-1] == 3
    diff = np.abs(a.astype("i2") - b)
    changed = np.any(diff != 0, axis=-1)
    by_frame = changed.sum((1, 2))
    ids = np.flatnonzero(by_frame)
    return dict(
        differentFrames=len(ids),
        differentPixels=int(by_frame.sum()),
        distinctPositions=int(changed.any(0).sum()),
        firstFrame=int(ids[0]) if ids.size else None,
        peakChannelGap=int(diff.max()),
    )


def experiment(pair):
    capture = []
    audit = twin(pair, capture)
    (cmd, left), (other, right) = capture
    assert cmd == other and cmd[cmd.index("-crf") + 1] == "27"
    w, h = map(int, cmd[cmd.index("-s") + 1].split("x"))
    shape = (audit["frames"], h, w, 3)
    source = [np.stack(x).reshape(shape) for x in (left, right)]
    raw = compare(*source)
    assert raw["differentFrames"] == audit["rawDifferentFrames"]
    results = []
    with TemporaryDirectory(dir=g.ROOT.parent) as root:
        for codec, fmt, crf in VARIANTS:
            args = cmd.copy()
            args[args.index("-crf") + 1] = str(crf)
            args[args.index("-c:v") + 1] = codec
            args[args.index("-pix_fmt") + 1] = fmt
            decoded = []
            hashes = []
            for i, stream in enumerate(source):
                path = Path(root) / f"{i}.mp4"
                subprocess.run([*args, str(path)], input=stream.tobytes(), check=True)
                hashes.append(g.base.digest(path))
                output = subprocess.check_output(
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
                x = np.frombuffer(output, dtype="u1").reshape(shape)
                if fmt == "rgb24":
                    assert np.array_equal(x, stream)
                decoded.append(x)
            if crf == 27:
                assert hashes == [pair["sha"]] * 2
            results.append(
                dict(
                    codec=codec,
                    pixelFormat=fmt,
                    crf=crf,
                    sha256=hashes,
                    **compare(*decoded),
                )
            )
    return dict(
        **pair,
        frames=shape[0],
        width=w,
        height=h,
        originalCommand=cmd,
        sourceHashes=[sha256(x.tobytes()).hexdigest() for x in source],
        sourceRGB=raw,
        variants=results,
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("No usar -O")
    g.init()
    pairs = g.base.read(g.ROOT / "intervencion.json")["byteIdenticalPairs"]
    data = [experiment(pair) for pair in pairs]
    print(json.dumps(data, indent=1, allow_nan=False))
