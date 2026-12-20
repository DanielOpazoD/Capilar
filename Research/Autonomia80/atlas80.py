"""Muestreo progresivo y seguimiento de parches a partir de imágenes."""

from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
import torch
from inferir67 import load, run
from reposo69 import decode, points, segment
from textura71 import anchors, patch, register, relief, windows

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build" / "r80"


def grid():
    a = np.arange(8) * np.pi / 4
    ring = np.stack([np.cos(a), np.sin(a)], 1)
    base = np.vstack([np.zeros((1, 2)), 0.78 * ring[::2], 1.49 * ring])
    # Farther-point insertion fills the same disk, preserving the original 13.
    v = np.linspace(-1.49, 1.49, 63)
    xy = np.stack(np.meshgrid(v, v), -1).reshape(-1, 2)
    xy = xy[np.sum(xy**2, axis=1) <= 1.49**2]
    distance = np.sum((xy[:, None] - base[None]) ** 2, -1).min(1)
    ext = []
    for i in range(114):
        z = xy[distance.argmax()]
        ext.append(z)
        distance = np.minimum(distance, np.sum((xy - z) ** 2, 1))
    return np.vstack([base, ext]).astype("f")


GRID = grid()
W = np.exp(-((GRID[13:, None] - GRID[None, :13]) ** 2).sum(2) / 0.24)
W /= W.sum(1, keepdims=True)


def locations(p):
    old = anchors(
        np.concatenate(
            [p["origin"][None, None] + (p["xy"][0] - p["xy"][0, 0])[None], p["xy"][14:]]
        )
    )
    u = (old[:, 5] - old[:, 9]) / 2.98
    v = (old[:, 7] - old[:, 11]) / 2.98
    affine = (
        old[:, :1] + u[:, None] * GRID[None, :, 0:1] + v[:, None] * GRID[None, :, 1:2]
    )
    ext = affine[:, 13:] + W @ (old[:, :13] - affine[:, :13])
    return np.concatenate([old[:, :13], ext, old[:, 13:]], axis=1).astype("f")


def extract(path, seg, p):
    f = windows(path, seg)
    coords = locations(p)
    base = coords[0]
    tpl = relief(f[0])
    var = (
        cv.boxFilter(tpl.astype("f") ** 2, -1, (13, 13))
        - cv.boxFilter(tpl.astype("f"), -1, (13, 13)) ** 2
    )
    detail = np.sqrt(np.maximum(0, patch(var, base)))
    strength = detail / (4 + detail)
    out = np.empty((39, 150, 4), "f")
    for i, (im, prior) in enumerate(zip(f, coords, strict=True)):
        if i:
            xy, q, _ = register(tpl, relief(im), base, prior, strength)
        else:
            xy, q = base, strength
        out[i, :, :3] = patch(cv.GaussianBlur(im, (5, 5), 0.95), xy)[:, ::-1]
        out[i, :, 3] = q
    assert np.isfinite(out).all()
    return out.astype("e")


@lru_cache
def tracker():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    return [load(i) for i in range(3)]


def observe(path):
    nets = tracker()
    t, x = decode(path)
    seg = segment(t, x)
    if isinstance(seg, str):
        return None, None
    z, q = run(nets, x[seg["ids"]][None])
    p = points(t, x, seg, z[0], q[0])
    if isinstance(p, str):
        return None, None
    return extract(path, seg, p), seg["start"]
