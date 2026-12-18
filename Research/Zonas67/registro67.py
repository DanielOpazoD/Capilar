"""Reanclar el tejido a sus contornos después de la retirada. No acumular deriva entre fotogramas."""

import cv2 as cv
import numpy as np

from trayectoria67 import onset


def align(source, dest, grid, center, initial):
    params = dict(
        winSize=(11, 11), maxLevel=2, criteria=(cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT, 12, 0.02)
    )
    moved, ok, error = cv.calcOpticalFlowPyrLK(source, dest, grid, None, **params)
    back, backok, _ = cv.calcOpticalFlowPyrLK(dest, source, moved, None, **params)
    valid = (
        (ok[:, 0] > 0)
        & (backok[:, 0] > 0)
        & (np.linalg.norm(grid - back, axis=1) < 0.95)
        & (np.linalg.norm(moved - grid, axis=1) < 9)
    )
    if valid.sum() < 4:
        return initial.copy(), 0
    p = grid[valid] - center
    u = (moved - grid)[valid]
    wt = 1.0 / (1 + (p * p).sum(1) / 170) / (1 + error[valid, 0] / 7.0)
    # Ajuste robusto de una semejanza local. Las deformaciones pequeñas pueden diferir entre zonas.
    basis = np.column_stack((np.ones(len(u)), p))
    for _ in range(3):
        m = basis.T * wt
        C = np.linalg.solve(m @ basis + np.diag([0.0001, 55.0, 55.0]), m @ u)
        C[1:] = 0.5 * np.array(
            [[C[1, 0] + C[2, 1], C[1, 1] - C[2, 0]], [C[2, 0] - C[1, 1], C[1, 0] + C[2, 1]]]
        )
        residual = u - basis @ C
        wt = wt / (1.0 + np.sum(residual**2, 1) / 1.25)
    local = initial - center
    a = np.exp(-np.sum((local[:, None] - p[None]) ** 2, 2) / 72.0) * wt
    disp = np.column_stack((np.ones(13), local)) @ C + (a @ residual) / (a.sum(1, keepdims=True) + 1.0)
    return (initial + disp).astype("f"), int(valid.sum())


def register(x, z, q, t):
    start, _ = onset(q, z, t)
    raw = z.mean(0)[:, :, :2]
    out = raw.copy()
    count = np.zeros(len(x), int)
    if start is None:
        return out, count
    j = int(np.searchsorted(t, start + 0.5))
    if j >= len(x):
        return out, count
    # El canal rojo y los bordes de la silueta suelen variar menos que el verde durante la recuperación.
    gray = np.rint(x[..., 2] * 0.70 + x[..., 1] * 0.30).astype("u1")
    ref = gray[j]
    initial = raw[j].copy()
    center = initial.mean(0)
    offsets = np.stack(np.meshgrid(np.arange(-16, 17, 4), np.arange(-16, 17, 4)), 2).reshape(-1, 2)
    grid = (center + offsets).astype("f")
    radius = np.linalg.norm(offsets, axis=1)
    grid = grid[
        (grid[:, 0] > 1)
        & (grid[:, 0] < 46)
        & (grid[:, 1] > 1)
        & (grid[:, 1] < 78)
        & (radius >= 4)
        & (radius <= 19)
    ]
    if len(grid) < 4:
        return out, count
    count[j] = len(grid)
    for k in range(j + 1, len(x)):
        anchor, support = align(ref, gray[k], grid, center, initial)
        count[k] = support
        # Disminuir la contribución del detector si salta hacia otro dedo.
        diff = raw[k] - anchor
        discrepancy = np.linalg.norm(diff.mean(0))
        trust = 0.36 / (1 + (discrepancy / 1.50) ** 4)
        out[k] = anchor + trust * diff
    return out, count


def one(args):
    from trayectoria67 import clock

    root, name, seed, fps = args
    cv.setNumThreads(1)
    with (
        np.load(root / name / f"{seed}.npz", allow_pickle=False) as f,
        np.load(root / "pred" / f"{seed}.npz", allow_pickle=False) as pred,
    ):
        rgb = f["rgb"]
        z = pred["z"]
        q = pred["q"]
    coords = [register(x, v, u, clock(len(x), fps))[0] for x, v, u in zip(rgb, z, q, strict=True)]
    np.save(root / "anclas" / f"{seed}.npy", np.stack(coords), allow_pickle=False)
    return seed


def bank(name):
    import json
    import time
    from concurrent.futures import ProcessPoolExecutor
    from pathlib import Path

    from banco67 import ROOT, save, sha
    from inferir67 import fingerprint, ids_for

    s = time.monotonic()
    assert json.loads((ROOT / "pred" / f"{name}.json").read_text()) == fingerprint()
    (ROOT / "anclas").mkdir(exist_ok=True)
    meta = {r["seed"]: r["fps"] for r in json.loads((ROOT / f"{name}.json").read_text())}
    args = [(ROOT, name, i, meta[i]) for i in ids_for(name)]
    with ProcessPoolExecutor(7) as pool:
        for j, _ in enumerate(pool.map(one, args)):
            if (j + 1) % 80 == 0:
                print(name, j + 1, round(time.monotonic() - s, 2), flush=True)
    save(
        ROOT / "anclas" / f"{name}.json",
        dict(registro=sha(Path(__file__)), net=fingerprint(), count=len(args)),
    )


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        bank(name)
