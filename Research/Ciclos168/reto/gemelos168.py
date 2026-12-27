"""Repetir la codificación para verificar gemelos factoriales con el mismo MP4."""

import json
import subprocess
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import generar168 as g


def twin(pair, capture=None):
    seed = pair["seed"]
    a, b = pair["slots"]
    assert b == a + 1 and a % 2 == 0
    rows = g.base.read(g.FOLDER / f"{seed}.json")
    records = rows[a : b + 1]
    keys = [r["key"] for r in records]
    expected = pair["shaPair"] if "shaPair" in pair else [pair["sha"]] * 2
    assert [r["sha"] for r in records] == expected
    assert records[0]["paired82"] == keys[1] and records[1]["paired82"] == keys[0]
    clips = [(g.FOLDER / "clips" / (key + ".mp4")).read_bytes() for key in keys]
    assert (clips[0] == clips[1]) == (expected[0] == expected[1])
    curves, times, streams = [], [], []
    sim = g.base.sim
    popen = subprocess.Popen

    @contextmanager
    def record(*args, **kwargs):
        if capture is not None:
            capture.append((list(args[0][:-1]), streams[-1]))
        with popen(*args, **kwargs) as proc:

            def write(frame):
                streams[-1].append(np.frombuffer(frame, dtype=np.uint8))
                return proc.stdin.write(frame)

            proxy = SimpleNamespace(stdin=SimpleNamespace(write=write))
            yield proxy
        proxy.returncode = proc.returncode

    with TemporaryDirectory(dir=g.ROOT.parent) as tmp:
        for j, (r, h, _, _) in enumerate(g.base.series("reto", seed)):
            if j == 0:
                h.baseMaps = {}
            if j not in (a, b):
                continue
            streams.append([])
            camera = sim.Shade(r, h)
            camera.refine = True
            with patch.object(subprocess, "Popen", record):
                meta = sim.paint(h, r, Path(tmp), camera, sim.fields)
            assert meta["sha256"] == expected[j - a] and r["key"] == keys[j - a]
            k0 = round(30 * r["start"])
            d, t = sim.fields(h, r, np.arange(-k0, 301) / 30)[3:]
            curves.append(d)
            times.append(t)
    frames = k0 + 301
    assert [len(x) for x in streams] == [frames] * 2
    assert times == [records[0]["T"], None] and times[0] is not None
    assert min(curves[0]) <= 0.1 < min(curves[1])
    diff = np.abs(curves[0] - curves[1])
    fork = int(np.flatnonzero(diff > 1e-11)[0])
    assert fork == records[1]["fork"]
    changes = [np.abs(x.astype("i2") - y) for x, y in zip(*streams, strict=True)]
    changed = [i for i, x in enumerate(changes) if x.any()]
    assert not changed or changed[0] >= fork
    return dict(
        **pair,
        bank="estres",
        keys=keys,
        frames=frames,
        fork=fork,
        onsetFrame=k0,
        simulatedT90=times,
        minDeficit=[float(d.min()) for d in curves],
        finalDeficit=[float(d[-1]) for d in curves],
        maxGap=float(diff.max()),
        rawDifferentFrames=len(changed),
        rawFirstDifference=changed[0] if changed else None,
        rawPeakRGB=max(int(x.max()) for x in changes),
        crf=records[0]["crf"],
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("No usar -O")
    g.init()
    pairs = g.base.read(g.ROOT / "intervencion.json")["byteIdenticalPairs"]
    print(json.dumps([twin(pair) for pair in pairs], allow_nan=False))
