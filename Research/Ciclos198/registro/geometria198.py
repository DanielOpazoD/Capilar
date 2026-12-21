"""Equivarianza física del centro previo al refinamiento por relieve.

Solo para auditar. La transformación del simulador no se introduce en el lector.
"""

import json

import cv2 as cv
import numpy as np
from estres90 import paths, schedule

from contraste198 import AXES, BANK, OUT, read


def main():
    cv.setNumThreads(1)
    rows = read(OUT / "Contraste.json")["cases"]
    results = []
    for i in range(0, len(rows), 8):
        for j, k in AXES["camera"]:
            a, b = rows[i + j], rows[i + k]
            if a["reason"] != "ok" or b["reason"] != "ok" or a["origin"] != b["origin"]:
                continue
            assert a["seed"] == b["seed"] and a["start"] == b["start"]
            cap = cv.VideoCapture(
                str(BANK / "reto/clips" / (a["key"] + ".mp4")),
                cv.CAP_FFMPEG,
                [cv.CAP_PROP_N_THREADS, 1],
            )
            try:
                assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 30.0
                w = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
            finally:
                cap.release()
            cfg = schedule(a["seed"])
            _, affine = paths(cfg, w, h)
            secs = 0.5 + 0.25 * np.arange(38) + (a["origin"] - a["start"])
            frame = np.floor(30 * secs + 0.5 - 1.0e-7).astype(int)
            assert frame.min() / 30 > cfg["cameraStart"] and frame.max() <= 300
            scale = np.array([w / 144, h / 256])
            item = {"seed": a["seed"], "source": a["key"], "motion": b["key"]}
            with (
                np.load(OUT / (a["key"] + ".npz")) as f,
                np.load(OUT / (b["key"] + ".npz")) as g,
            ):
                for kind in ["centers", "dragged"]:
                    stationary = (f[kind] + 0.5) * scale - 0.5
                    moved = (g[kind] + 0.5) * scale - 0.5
                    mapped = np.einsum(
                        "tij,tj->ti",
                        affine[frame],
                        np.column_stack([stationary, np.ones(38)]),
                    )
                    err = np.linalg.norm((moved - mapped) / scale, axis=1)
                    item[kind] = {
                        "median": float(np.median(err)),
                        "tail": float(np.mean(err[-5:])),
                        "p95": float(np.quantile(err, 0.95)),
                    }
            results.append(item)
    report = {
        "pairs": len(results),
        "anchorBetterTail": sum(
            r["centers"]["tail"] < r["dragged"]["tail"] for r in results
        ),
    }
    for kind in ["centers", "dragged"]:
        report[kind] = {
            name: float(np.median([r[kind][name] for r in results]))
            for name in ["median", "tail", "p95"]
        }
    print(report)
    report["cases"] = results
    (OUT / "Geometria.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
