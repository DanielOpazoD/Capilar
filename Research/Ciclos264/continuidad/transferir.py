"""Transferencia del registro a clips existentes. Sin etiquetar T90 ni exportar imágenes."""

import argparse, json, sys
from pathlib import Path
import numpy as np
import cv2 as cv
from reciente import Recent

base = Path(__file__).resolve().parents[2]
for folder in [
    "Ciclos258/continuidad",
    "Ciclos240/tejido",
    "Ciclos228/tejido",
    "Ciclos228",
    "Ciclos156",
]:
    sys.path.append(str(base / folder))
sys.path.insert(0, str(base / "Ciclos258/continuidad"))
from puente import Connect
from recodificar262 import from_video, geometry


def measure(path, mark=None):
    if mark is None:
        from privado241 import locate

        geo = locate(path)
        center = np.array(geo["center"])
        axis = np.array(geo["axis"]) * 3.7
    frames = []
    for i, (time, frame) in enumerate(from_video(path, mark is not None)):
        if not i:
            origin = time
            if mark is not None:
                center, axis = geometry(frame, mark)
        if mark is None and time - origin < geo["ref"]:
            continue
        scale = 54 / np.linalg.norm(axis)
        start = np.array([100.0, 100.0])
        field = cv.resize(
            frame[:, :, 1], None, fx=scale, fy=scale, interpolation=cv.INTER_AREA
        )
        pt = (center + 0.5) * scale - 0.5
        # Se conservan los márgenes reales al recortar. Nunca se emplea el
        # desplazamiento sintético como actualización del centro buscado.
        src = cv.getRectSubPix(field, (201, 201), tuple(pt))
        if not frames:
            bridge = [Connect(start * 3, axis * scale * 3) for _ in range(2)]
            models = [Recent(src, start, axis * scale) for _ in range(2)]
        step = np.rint(7 * np.sin([0.41 * len(frames), 0.27 * len(frames)]))
        moved = cv.warpAffine(
            src,
            np.float32([[1, 0, step[0]], [0, 1, step[1]]]),
            (201, 201),
            borderMode=cv.BORDER_REFLECT_101,
        )
        data = []
        for im, tracker in zip([src, moved], bridge):
            shift, link = tracker.track(time - origin, im)
            coord = start + shift / 3 if shift is not None else None
            data.append(
                [
                    None if link else coord,
                    coord,
                    *models[len(data)].locate(im, time - origin),
                ]
            )
        result = []
        for a, b in zip(*data):
            result.append(
                [
                    a is not None,
                    np.linalg.norm(b - a - step)
                    if a is not None and b is not None
                    else np.nan,
                ]
            )
        frames.append(result)
    return np.array(frames)


def report(data):
    result = dict(n=len(data), frames=sum(map(len, data)))
    full = np.concatenate(data)
    for j, k in enumerate(["direct", "bridge", "anchors", "recent"]):
        times = full[:, j, 0]
        errors = full[:, j, 1]
        ok = errors[np.isfinite(errors)]
        result[k] = dict(
            n=int(times.sum()),
            both=len(ok),
            within=int((ok <= 2.7).sum()),
            median=float(np.median(ok)) if len(ok) else None,
            p90=float(np.quantile(ok, 0.9)) if len(ok) else None,
            perVideo=[int(a[:, j, 0].sum()) for a in data],
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--local", type=Path)
    args = parser.parse_args()
    if args.local:
        a = [measure(args.local)]
    else:
        from entradas156 import available
        from fuentes230 import MARKS, ORDINALS

        records = list(available())
        assert len(records) == 70
        a = []
        for i, mark in zip(ORDINALS, MARKS, strict=True):
            path, source, _ = records[i]
            assert source == ("finger" if i >= 37 else "evidence2")
            a.append(measure(path, mark))
            print(len(a), flush=True, file=sys.stderr)
    print(json.dumps(report(a), indent=1, allow_nan=False))
