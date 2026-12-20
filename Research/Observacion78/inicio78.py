"""Exploratory motion onset in clips beginning with the operator already present.
Never authorizes a T90. No use of ground-truth coordinates or onset in onset().
"""

import json
from pathlib import Path
import numpy as np
import cv2 as cv
from reposo69 import decode

ROOT = Path(__file__).resolve().parents[2] / "build"


def onset(t, x):
    if len(x) < 18 or t[-1] - t[0] < 0.55:
        return None
    y = x.astype("f")

    def spatial(v):
        # subtract frame-wide exposure jumps
        d = v - v.mean((1, 2), keepdims=True)
        u = np.mean(np.minimum(d * d, 100**2), 3)
        tiles = u.reshape(-1, 8, 10, 6, 8).mean((2, 4)).reshape(len(u), -1)
        return np.sqrt(np.sort(tiles, axis=1)[:, -5:].mean(1))

    change = spatial(np.diff(y, axis=0))
    peak = int(change.argmax())
    if peak < 7:
        return None
    base = change[: min(peak, 9)]
    bg = np.median(base)
    noise = 1.48 * np.median(abs(base - bg))
    if change[peak] < max(6, bg * 2.7, bg + 5 * noise):
        return None
    floor = max(1.8, bg + 3 * noise, bg + 0.10 * (change[peak] - bg))
    j = peak
    while j > 1 and t[peak] - t[j] < 0.5 and max(change[j - 2 : j]) > floor:
        j -= 1
    if j < 3 or peak + 4 >= len(y):
        return None
    if spatial((y[peak + 3 : peak + 4] - np.median(y[:j], 0)))[0] < 9:
        return None
    return float(t[j])


def test(folder, n):
    rng = np.random.default_rng(78001)
    stats = []
    for arm in ["examen", "replica"]:
        table = json.loads((folder / (arm + ".json")).read_text())
        for r in table[::6][:n]:
            t, x = decode(folder / arm / "clips" / (r["key"] + ".mp4"))
            start = r["start"]
            # Randomized hidden duration. Empty window follows the retreat.
            i = t >= start - min(r["pressure"] - 0.18, rng.uniform(0.68, 1.9))
            i &= t < start + 1.65
            guess = onset(t[i], x[i])
            control = (t >= start + 1.0) & (t < start + 3.5)
            false = onset(t[control], x[control])
            stats.append((None if guess is None else guess - start, false is not None))
    e = np.array([abs(v) for v, _ in stats if v is not None])
    return dict(
        n=len(stats),
        identified=len(e),
        within100ms=int((e < 0.1).sum()),
        mae=float(e.mean()) if len(e) else None,
        controlCandidates=sum(f for _, f in stats),
    )


if __name__ == "__main__":
    import sys

    cv.setNumThreads(1)
    if sys.argv[1] == "local":
        path = Path(sys.argv[2])
        t, x = decode(path)
        print(t[-1], onset(t, x))
    else:
        print(json.dumps(test(ROOT / sys.argv[1] / sys.argv[2], int(sys.argv[3]))))
