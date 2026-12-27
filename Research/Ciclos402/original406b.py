"""Regenerar las entradas al codificador en un directorio temporal y verificar sus huellas.
Los campos RGB de referencia nunca llegan al lector. Se estudia el códec por pares.
"""

import json
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

import banco406

HERE = Path(__file__).resolve().parent
ROOT = banco406.ROOT
SCRATCH = ROOT.parent / "apoyo406b"


class Frames:
    """Una secuencia por flujo. Dos niveles CRF reciben los mismos bytes."""

    def __init__(self, path, first):
        self.path = path
        self.first = first
        self.hashes = []
        self.frames = []

    def write(self, buf):
        if len(self.hashes) >= self.first:
            self.frames.append(buf)
        self.hashes.append(sha256(buf).digest())
        return len(buf)


def decode(row, offset):
    import cv2

    path = ROOT / "clips" / (row["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == row["sha"]
    cap = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    try:
        assert cap.isOpened() and cap.get(5) == 30
        for _ in range(offset):
            assert cap.grab()
        out = []
        for _ in range(61):
            ok, bgr = cap.read()
            assert ok
            out.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        return np.stack(out)
    finally:
        cap.release()


def projection(original, encoded):
    x = original.astype("f")
    y = encoded.astype("f")
    xx = float(np.sum(x * x, dtype="d"))
    yy = float(np.sum(y * y, dtype="d"))
    xy = float(np.sum(x * y, dtype="d"))
    if xx <= 0:
        return {"rawRMS": 0.0, "gain": None, "cosine": None}
    return {
        "rawRMS": float(np.sqrt(xx / x.size)),
        "gain": xy / xx,
        "cosine": xy / (xx * yy) ** 0.5 if yy else 0.0,
    }


def compare(pair, streams):
    by = {(r["case"], r["crf"]): r for r in pair}
    left, right = by["llega", 18], by["detenida", 18]
    start = round(left["start"] * 30)
    offset = start + 240
    a, b = streams[left["key"]], streams[right["key"]]
    assert len(a.hashes) == len(b.hashes) == start + 301
    first = next(
        i - start
        for i, (l, r) in enumerate(zip(a.hashes, b.hashes, strict=True))
        if l != r
    )
    assert first >= 0
    item = {k: left[k] for k in ("seed", "family", "motion", "light", "T", "contrast")}
    item.update(firstRGB=first, limit=right["limit"])
    orig = np.frombuffer(b"".join(a.frames), np.uint8).astype("f") - np.frombuffer(
        b"".join(b.frames), np.uint8
    ).astype("f")
    for crf in [18, 28]:
        v = by["llega", crf]
        w = by["detenida", crf]
        y = decode(v, offset).astype("f") - decode(w, offset).astype("f")
        x = orig.reshape(y.shape)
        stop = max(round(left["T"] * 30) - 240, 0)
        # Desde max(8, T90) hasta 9,9 s. Media temporal de las diferencias con signo.
        x = x[stop:58]
        y = y[stop:58]
        assert len(x) >= 43 and x.shape == y.shape
        item[str(crf)] = {
            "key": v["key"],
            "control": w["key"],
            "image": projection(x, y),
            "mean": projection(x.mean(0), y.mean(0)),
        }
    return item


def worker(seed):
    from factorial362 import Branch

    target = SCRATCH / f"{seed}.json"
    streams = {}

    class Recorder(Branch):
        def __enter__(self):
            assert "rgb24" in self.cmd
            for k, path in self.paths.items():
                path.touch()
                # Solo se conserva el flujo de entrada de CRF 18 en memoria.
                # La instancia heredada calcula el hash de ambos antes de escribir.
                channel = (
                    Frames(path, self.start + 240)
                    if k[-1] == 18
                    else SimpleNamespace(write=len)
                )
                self.streams[k] = SimpleNamespace(stdin=channel, returncode=0)
                if k[-1] == 18:
                    streams[path.stem] = channel
            return self

    source = json.loads((ROOT / f"meta/{seed}.json").read_text())
    with tempfile.TemporaryDirectory(dir=SCRATCH) as home:
        out = Path(home)
        (out / "meta").mkdir()
        (out / "clips").mkdir()
        with (
            patch("factorial362.Branch", Recorder),
            patch.object(banco406, "ROOT", out),
        ):
            assert banco406.make(seed) == seed
        again = json.loads((out / f"meta/{seed}.json").read_text())
    pairs = defaultdict(list)
    for a, b in zip(source, again, strict=True):
        assert all(a[k] == b[k] for k in a if k != "sha")
        if a["case"] != "nula":
            pairs[a["family"], a["light"], a["motion"]].append(a)
    result = [compare(group, streams) for group in pairs.values()]
    assert len(result) == 4
    target.write_text(json.dumps(result, allow_nan=False))
    return seed


def run():
    SCRATCH.mkdir(exist_ok=True, parents=True)
    seeds = [s for seq in banco406.GROUPS.values() for s in seq]
    if "--one" in sys.argv:
        seeds = seeds[:1]
    with ProcessPoolExecutor(4, initializer=banco406.renderer) as pool:
        for seed in pool.map(worker, seeds):
            print(seed, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    run()
