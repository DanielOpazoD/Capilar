"""Experimento exploratorio posterior con la pareja de MP4 idénticos."""

import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np

from banco378 import GROUPS, ROOT, renderer


def decode(path):
    movie = cv.VideoCapture(str(path))
    data = []
    try:
        while True:
            ok, frame = movie.read()
            if not ok:
                break
            data.append(frame)
    finally:
        movie.release()
    assert data
    return np.asarray(data)


def main():
    renderer()
    import factorial362 as scene

    source = scene.Branch
    seed = 29804093
    ref = json.loads((ROOT / f"meta/{seed}.json").read_text())
    assert len(ref) == 2 and ref[0]["sha"] == ref[1]["sha"]
    assert ref[0]["feed"] != ref[1]["feed"] and ref[0]["raw"] != ref[1]["raw"]
    cases = []
    # Conservar el flujo exacto a la entrada del codificador en una segunda copia.
    streams = []

    class Capture(source):
        def __enter__(self):
            super().__enter__()
            assert len(self.streams) == 1
            key, proc = next(iter(self.streams.items()))
            sink = bytearray()
            streams.append((sink, list(self.cmd)))

            class Tee:
                def write(_, data):
                    sink.extend(data)
                    return proc.stdin.write(data)

                def close(_):
                    return proc.stdin.close()

            class Proxy:
                stdin = Tee()

                def __getattr__(_, attr):
                    return getattr(proc, attr)

            self.streams[key] = Proxy()
            return self

    with TemporaryDirectory(dir=ROOT) as work:
        folder = Path(work)
        for sub in ("meta", "clips", "fotos"):
            (folder / sub).mkdir()
        scene.B, scene.SETS, scene.Branch = folder, GROUPS, Capture
        scene.create(seed)
        import subprocess

        for row, (buf, cmd) in zip(ref, streams, strict=True):
            assert sha256(buf).hexdigest() == row["feed"]
        for crf in (0, 15, 18, 21, 25, 28):
            decoded = []
            hashes = []
            for row, (buf, cmd) in zip(ref, streams, strict=True):
                path = folder / f"{row['key']}-{crf}.mp4"
                args = list(cmd[:-1]) + [str(path)]
                args[args.index("-crf") + 1] = str(crf)
                subprocess.run(args, input=buf, check=True, timeout=90)
                decoded.append(decode(path))
                hashes.append(sha256(path.read_bytes()).hexdigest())
                if crf == 28:
                    assert hashes[-1] == row["sha"]
            x, y = decoded
            assert x.shape == y.shape
            changes = np.any(x != y, axis=-1)
            count = changes.sum((1, 2))
            cases.append(
                {
                    "crf": crf,
                    "identical": hashes[0] == hashes[1],
                    "frames": len(x),
                    "differentFrames": int((count > 0).sum()),
                    "differentPixels": int(count.sum()),
                    "hashes": hashes,
                }
            )
            print(crf, int((count > 0).sum()), int(count.sum()))
    summary = {
        "seed": seed,
        "data": [{k: r[k] for k in ("T", "limit", "feed", "raw")} for r in ref],
        "changedInputBytes": sum(
            x != y for x, y in zip(streams[0][0], streams[1][0], strict=True)
        ),
        "rates": cases,
    }
    Path(__file__).with_name("Compresion382.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
