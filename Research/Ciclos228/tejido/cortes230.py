"""Exploración posterior al cierre para localizar las falsas continuidades de cámara."""

from collections import defaultdict
import json
import cv2 as cv
import numpy as np
from evaluar230 import estimate, Reader, Tracker
from fuentes230 import clips, HERE, ANCHORS, WIDTH, HEIGHT


def study():
    cv.setNumThreads(1)
    images = [
        np.stack(
            [cv.resize(f, (WIDTH, HEIGHT), interpolation=cv.INTER_AREA) for f in c]
        )
        for c in clips()
    ]
    family = [0] * 12 + [1] + [2] * 5
    groups = defaultdict(list)
    for j, source in enumerate(images):
        reader = Reader(source[0], ANCHORS)
        base = Tracker(source[0], ANCHORS)
        for k, target in enumerate(images):
            if k == j:
                label = "controlMismoVideo"
            elif family[j] != family[k]:
                label = "entreSeries"
            elif family[j] == 0:
                label = "serieOperador"
            else:
                label = "serieInstrumento"
            p = estimate(reader, base, target[-1])
            visible = reader.visibility(target[-1], p["nuevo"])
            groups[label].append(
                [
                    p["base"] is not None,
                    p["nuevo"] is not None,
                    bool(visible[0] and visible.sum() >= 7),
                ]
            )
    result = {}
    for name, rows in groups.items():
        result[name] = dict(
            pairs=len(rows),
            **dict(zip(["base", "nuevo", "centroY7"], np.sum(rows, 0).tolist())),
        )
    assert sum(v["pairs"] for v in result.values()) == 324
    return result


if __name__ == "__main__":
    data = study()
    dest = HERE / "Cortes.json"
    if not dest.exists():
        dest.write_text(json.dumps(data, indent=1) + "\n")
    assert data == json.loads(dest.read_text())
    print(data)
