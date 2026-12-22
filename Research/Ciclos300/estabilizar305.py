"""Piloto exploratorio. Estabilizar con la imagen, sin datos del simulador ni de la toma quieta."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos300"
TABLE = ROOT / "Estabilizacion305.csv"


class Estimate:
    def __init__(self, im):
        import cv2 as cv

        self.template = im[:, :, 2].copy()
        self.points = cv.goodFeaturesToTrack(self.template, 120, 0.004, 5, blockSize=5)
        self.options = {
            "winSize": (19, 19),
            "maxLevel": 2,
            "criteria": (cv.TERM_CRITERIA_COUNT | cv.TERM_CRITERIA_EPS, 18, 0.05),
        }

    def estimate(self, im):
        import cv2 as cv

        if self.points is None or len(self.points) < 5:
            return None
        red = im[:, :, 2].copy()
        x = self.points
        y, ok, _ = cv.calcOpticalFlowPyrLK(self.template, red, x, None, **self.options)
        back, valid, _ = cv.calcOpticalFlowPyrLK(
            red, self.template, y, None, **self.options
        )
        mask = (
            (valid > 0) & (ok > 0) & (np.linalg.norm(x - back, axis=2) < 1.25)
        ).ravel()
        if mask.sum() < 5:
            return None
        M, good = cv.estimateAffinePartial2D(
            x[mask], y[mask], ransacReprojThreshold=1.8, maxIters=250
        )
        if (
            M is None
            or good.sum() < max(5, mask.sum() * 0.50)
            or not 0.85 < np.linalg.det(M[:, :2]) < 1.2
        ):
            return None
        return M


class Stream:
    def __init__(self, source, start, matrices):
        self.stream = source
        self.start = start
        self.matrices = matrices
        self.index = 0

    def __getattr__(self, k):
        return getattr(self.stream, k)

    def read(self):
        import cv2 as cv

        ok, im = self.stream.read()
        if not ok:
            return ok, im
        if self.index == 0:
            self.first = self.stream.get(cv.CAP_PROP_POS_MSEC)
            self.estimator = Estimate(im)
        rel = (self.stream.get(cv.CAP_PROP_POS_MSEC) - self.first) / 1000 - self.start
        i = self.index
        self.index += 1
        if rel <= 0 or rel > 9.9:
            return ok, im
        if i not in self.matrices:
            self.matrices[i] = self.estimator.estimate(im)
        M = self.matrices[i]
        if M is None:
            return ok, im
        h, w = im.shape[:2]
        return ok, cv.warpAffine(
            im,
            M,
            (w, h),
            flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP,
            borderMode=cv.BORDER_REPLICATE,
        )


def infer(path):
    import atlas80 as atlas
    import cv2 as cv
    from atlas181 import detail
    from datos186 import transform
    from previo80 import engine

    from senales301 import signals

    t, x = atlas.decode(path)
    seg = atlas.segment(t, x)
    if isinstance(seg, str):
        return {}
    matrices = {}
    capture = cv.VideoCapture

    def open_stream(file):
        return Stream(capture(file), seg["start"], matrices)

    with patch.object(cv, "VideoCapture", side_effect=open_stream):
        u, images = atlas.decode(path)
        np.testing.assert_array_equal(t, u)
        z, q = atlas.run(engine().tracker, images[seg["ids"]][None])
        p = atlas.points(t, images, seg, z[0], q[0])
        if isinstance(p, str):
            return {}
        raw = atlas.extract(path, seg, p)
    e = signals(transform(detail(raw[None])))
    return {
        "frames": len(matrices),
        "usable": sum(m is not None for m in matrices.values()),
        "p": float(e["prob"][0]),
        "date": float(e["date"][0]),
    }


def run(job):
    import cv2 as cv
    import torch

    torch.set_num_threads(1)
    cv.setNumThreads(1)
    file, key = job
    return key, infer(file)


def export():
    from sello304 import verify

    verify()
    paths = {}
    for group, base in (("examen", 25100001), ("confirmacion", 25200001)):
        folder = CACHE / group / "reto"
        for i in range(4):
            for seed in range(base + i * 12, base + i * 12 + 6):
                items = json.loads((folder / f"{seed}.json").read_text())
                for row in items[4:6]:
                    key = row["key"]
                    assert row["arm90"] == "movimiento" and key not in paths
                    paths[key] = folder / "clips" / (key + ".mp4")
    with ProcessPoolExecutor(3) as pool:
        out = dict(pool.map(run, [(f, k) for k, f in paths.items()]))
    assert len(out) == 96
    with TABLE.open("w") as f:
        w = csv.DictWriter(
            f, ["key", "frames", "usable", "p", "date"], lineterminator="\n"
        )
        w.writeheader()
        for k, z in out.items():
            w.writerow(dict(key=k, **z))
    verify()


def summary():
    with TABLE.open() as f:
        obs = {z["key"]: z for z in csv.DictReader(f)}
    assert len(obs) == 96
    with (ROOT / "Tomas305.csv").open() as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if r["serie"] in ("examen", "confirmacion") and r["key"] in obs
        ]
    assert len(rows) == 96
    result = {}
    for series in ("examen", "confirmacion"):
        both = [
            (r, obs[r["key"]])
            for r in rows
            if r["serie"] == series and r["date"] and obs[r["key"]]["date"]
        ]
        positives = [(r, s) for r, s in both if r["T"]]
        controls = [(r, s) for r, s in both if not r["T"]]
        errors = np.array(
            [
                [float(r["date"]) - float(r["T"]), float(s["date"]) - float(r["T"])]
                for r, s in positives
            ]
        )
        scores = np.array([[float(r["prob"]), float(s["p"])] for r, s in controls])
        result[series] = {
            "positive": len(positives),
            "controls": len(controls),
            "missing": 48 - len(both),
            "above95": (scores > 0.95).sum(0).tolist(),
            "newAbove95": int(((scores[:, 0] <= 0.95) & (scores[:, 1] > 0.95)).sum()),
            "mae": abs(errors).mean(0).tolist(),
            "hit": (abs(errors) < 0.5).sum(0).tolist(),
            "large": (abs(errors) >= 1).sum(0).tolist(),
            "tracked": sum(int(s["usable"]) for r, s in both),
            "total": sum(int(s["frames"]) for r, s in both),
        }
    (ROOT / "Estabilizacion305.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(result)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    if "--exportar" in sys.argv:
        export()
    else:
        summary()
