"""Prueba exploratoria de cadenas de registro y perturbación de color conocida."""

from pathlib import Path
import argparse, json, sys
import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "captura"))
from seguir262 import Tracker
from recodificar262 import from_video, sample, geometry, perturbation
from revisar import summary


class Connect:
    def __init__(self, center, axis):
        self.center, self.axis = center, axis
        self.first = self.recent = None
        self.last = -np.inf

    def track(self, time, gray):
        if self.first is None:
            self.first = Tracker(gray, self.center, self.axis)
        move = self.first.displacement(gray)
        bridge = False
        if move is None and 0 < time - self.last <= 0.10001:
            v = self.recent.displacement(gray)
            if v is not None:
                move = self.shift + v
                bridge = True
        if move is not None:
            self.last = time
            self.shift = move
            self.recent = Tracker(gray, self.center + move, self.axis)
        return move, bridge


def alter(image, center, d, t):
    x, y = np.rint(center).astype(int)
    radius = int(np.ceil(0.52 * d))
    y0, y1 = max(0, y - radius), min(image.shape[0], y + radius + 1)
    x0, x1 = max(0, x - radius), min(image.shape[1], x + radius + 1)
    v = image.copy()
    if y1 > y0 and x1 > x0:
        j, i = np.ogrid[y0:y1, x0:x1]
        weight = np.exp(-((i - x) ** 2 + (j - y) ** 2) / (2 * (0.13 * d) ** 2))
        zone = v[y0:y1, x0:x1, 1]
        zone[:] = np.rint(zone * (1 + 0.05 * np.sin(2 * np.pi * t) * weight)).clip(
            0, 255
        )
    return v


def measure(path, mark=None, geo=None):
    if geo is not None:
        center, axis = np.asarray(geo["center"]), np.asarray(geo["axis"]) * 3.7
    pts = []
    signals = []
    error = []
    bridge = []
    for k, (time, frame) in enumerate(from_video(path, mark is not None)):
        if k == 0:
            start = time
            if mark is not None:
                center, axis = geometry(frame, mark)
            diameter = np.linalg.norm(axis)
            trackers = [Connect(center, axis) for _ in range(3)]
        if geo is not None and time - start < geo["release"] + 0.42:
            continue
        if not pts:
            origin = time
        h, w = frame.shape[:2]

        def small(frame):
            return cv.resize(
                frame[:, :, 1], (w // 3, h // 3), interpolation=cv.INTER_AREA
            )

        dt = time - origin
        delta = perturbation(len(pts), diameter)
        pts.append(time - start)
        still = small(frame)
        moved = cv.warpAffine(
            still,
            np.float32([[1, 0, delta[0] / 3], [0, 1, delta[1] / 3]]),
            (w // 3, h // 3),
            borderMode=cv.BORDER_REFLECT_101,
        )
        a, x = trackers[0].track(dt, still)
        b, y = trackers[1].track(dt, moved)
        signal = alter(frame, center + (a if a is not None else 0), diameter, dt)
        c, z = trackers[2].track(dt, small(signal))
        bridge.append([x, y, z])
        empty = np.full(7, np.nan)
        error.append(
            np.nan if a is None or b is None else np.linalg.norm((b - a) - delta)
        )
        signals.append(
            [
                sample(frame, center, axis),
                sample(frame, center - delta, axis),
                empty if a is None else sample(frame, center + a, axis),
                empty if b is None else sample(frame, center + b - delta, axis),
                empty if a is None else sample(signal, center + a, axis),
                empty if c is None else sample(signal, center + c, axis),
            ]
        )
    return dict(
        signals=np.asarray(signals),
        pts=np.array(pts),
        pixelError=np.asarray(error),
        bridges=np.array(bridge),
    )


def main():
    p = argparse.ArgumentParser()
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--local", type=Path)
    mode.add_argument("--publico", type=Path)
    args = p.parse_args()
    if args.local:
        from privado241 import locate

        v = measure(args.local, geo=locate(args.local))
        print(
            json.dumps(
                summary({k: d[None] for k, d in v.items()}), indent=1, allow_nan=False
            )
        )
        return
    from entradas156 import available
    from fuentes230 import MARKS, ORDINALS

    records = list(available())
    if len(records) != 70:
        raise ValueError("Revisar catálogo")
    rows = []
    for i, mark in zip(ORDINALS, MARKS, strict=True):
        path, source, _ = records[i]
        assert source == ("finger" if i >= 37 else "evidence2")
        rows.append(measure(path, mark=mark))
        print(len(rows), flush=True)
    np.savez_compressed(
        args.publico, **{k: np.stack([r[k] for r in rows]) for k in rows[0]}
    )


if __name__ == "__main__":
    main()
