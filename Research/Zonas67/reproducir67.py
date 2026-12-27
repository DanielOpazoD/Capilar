"""Ejecutar el adaptador individualmente desde los MP4 de examen, sin caché de imágenes ni de predicciones."""

from collections import Counter

import cv2 as cv
import torch

from banco67 import HERE, ROOT, decode, samples, save, sha
from inferir67 import DEVICE
from lector67 import Lector67
from relevo67 import read
from trayectoria67 import clock


def main():
    torch.set_num_threads(3)
    cv.setNumThreads(1)
    engine = Lector67()
    results = dict(device=DEVICE, videos=0, prior=0, added=0, abstained=0, differences=[], maxDelta=0.0)
    for name in ("examen", "camara", "replica"):
        base = read(ROOT / f"{name}-base.json")
        rows = read(ROOT / f"{name}-conservadas.json")
        count = Counter()
        for r, b in zip(rows, base, strict=True):
            assert r["key"] == b["key"]
            path = ROOT / name / "clips" / (r["key"] + ".mp4")
            assert sha(path) == r["sha"]
            capture = cv.VideoCapture(str(path))
            assert capture.isOpened()
            fps = capture.get(cv.CAP_PROP_FPS)
            indices = samples(fps, int(capture.get(cv.CAP_PROP_FRAME_COUNT)))
            capture.release()
            x = decode(path, indices)
            e = engine.medir(x, clock(len(x), fps), previo=b["event"])
            if b["event"] is not None:
                assert e is b["event"]
            count["prior" if b["event"] is not None else "abstained" if e is None else "added"] += 1
            if (e is None) != (r["zonas"]["seconds"] is None):
                results["differences"].append(r["key"])
            elif e is not None:
                d = max(
                    abs(e["t90"] - r["zonas"]["seconds"]),
                    abs(e["at"] - r["at"]),
                    abs(e["onset"] - r["onset"]),
                )
                results["maxDelta"] = max(results["maxDelta"], d)
                if d >= 0.001:
                    results["differences"].append(r["key"])
            results["videos"] += 1
        print(name, count, results["maxDelta"], len(results["differences"]), flush=True)
        for k, v in count.items():
            results[k] += v
    assert results["videos"] == 2304 and not results["differences"], results
    save(HERE / "Reproduccion.json", results)


if __name__ == "__main__":
    main()
