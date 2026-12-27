"""Análisis posterior a la generación, por fuera de las entradas del examen 167."""

from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import codec162
from gemelos162 import twin
import generar162 as g


def main():
    if not __debug__:
        raise ValueError("No usar -O")
    g.init()
    seed = 8000076
    rows = g.base.read(g.FOLDER / f"{seed}.json")[:2]
    original = rows[0]["sha"]
    capture = []
    info = twin(dict(seed=seed, slots=[0, 1], sha=original), capture)
    assert len(capture) == 2 and codec162.variants["rgb0"] == ("libx264rgb", "rgb24", 0)
    destination = g.ROOT.parent / "gemelos"
    destination.mkdir(exist_ok=True)
    copies, images = [], []
    with TemporaryDirectory(dir=destination) as folder, patch.object(
        codec162, "OUT", Path(folder)
    ):
        for i, (command, frames) in enumerate(capture):
            original_mp4 = g.FOLDER / "clips" / (rows[i]["key"] + ".mp4")
            header = re.search(rb"crf=([0-9.]+)", original_mp4.read_bytes())
            assert header and float(header.group(1)) == info["crf"] == rows[i]["crf"]
            assert int(command[command.index("-crf") + 1]) == info["crf"]
            width, height = map(int, command[command.index("-s") + 1].split("x"))
            raw = np.stack(frames).reshape(info["frames"], height, width, 3)
            decoded, details = codec162.encode(command, str(i), raw, "rgb0", original)
            np.testing.assert_array_equal(decoded, raw)
            assert details["rgbMAE"] == 0
            source = Path(folder) / "rgb0" / f"{i}.mp4"
            target = destination / source.name
            if not target.exists():
                source.replace(target)
            assert g.base.digest(target) == details["sha"]
            copies.append(dict(
                **details, filename=target.name, exactDecodedPixels=True,
                rgb24Sha256=sha256(raw.tobytes()).hexdigest(),
            ))
            images.append(decoded)
    different = np.any(images[0] != images[1], axis=3)
    counts = different.sum(axis=(1, 2))
    peak = int(counts.max())
    assert np.count_nonzero(counts) == info["rawDifferentFrames"]
    assert np.flatnonzero(counts)[0] == info["rawFirstDifference"]
    assert not counts[:info["fork"]].any()
    t90 = info["simulatedT90"][0]
    time = (np.arange(len(counts)) - info["onsetFrame"]) / 30
    result = dict(
        reference=info, fps=30, frameIndexBase=0, width=width, height=height,
        losslessRGB=copies, changedPixelsPerFrame=counts.tolist(),
        peakChangedPixels=peak, peakFrames=np.flatnonzero(counts == peak).tolist(),
        peakFraction=peak / (width * height),
        peakUntilT90=int(counts[time <= t90].max()),
        distinctCoordinates=int(different.any(axis=0).sum()),
        totalPixelFrames=int(counts.sum()),
    )
    (HERE / "ParesRGB.json").write_text(json.dumps(result, indent=1) + "\n")
    print({k:v for k,v in result.items() if k not in ("reference","changedPixelsPerFrame")})


if __name__ == "__main__":
    main()
