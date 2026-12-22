"""Inspección de una grabación privada y local. No genera tiempo de recuperación."""

import argparse
import json
import os
from pathlib import Path
from urllib.parse import quote

import cv2 as cv
import numpy as np
from privado241 import frames, locate, private_text

from cuadrantes248 import CORE, QUADS
from puente248 import Neighbor, advance

cv.setNumThreads(1)


def summarize(path, geo):
    ref = next(x for t, x in frames(path) if abs(t - geo["ref"]) < 1e-6)
    engine = Neighbor(ref, geo["center"], geo["axis"])
    observations = []
    for t, frame in frames(path):
        if t < geo["release"] - 0.001:
            continue
        if t - geo["release"] > 9.9:
            break
        observations.append((t, engine.observe(frame)))
    anchor = next(
        i for i, (t, _) in enumerate(observations) if abs(t - geo["ref"]) < 1e-6
    )
    rows = [None] * len(observations)
    for indices in [range(anchor, len(rows)), range(anchor, -1, -1)]:
        previous = None
        for index in indices:
            t, obs = observations[index]
            visible = t - geo["release"] >= 0.42
            r = obs[0]
            mask, used, previous = advance(obs, previous)
            if not visible:
                mask = None
            values = []
            for i, point in enumerate(r.xy):
                if not visible or not r.masks[:, i].any():
                    values.append(None)
                else:
                    values.append(
                        [
                            *point.astype(float).round(1).tolist(),
                            round(float(r.corr[i]), 3),
                            *[int(m[i]) for m in r.masks],
                            int(mask is not None and mask[i]),
                        ]
                    )
            admit = [*r.admitted.tolist(), mask is not None] if visible else [False] * 5
            count = [int(m.sum()) if visible else 0 for m in r.masks] + [
                int(mask.sum()) if mask is not None else 0
            ]
            centers = [bool(m[12]) and visible for m in r.masks] + [
                mask is not None and bool(mask[12])
            ]
            rows[index] = {
                "t": round(float(t), 6),
                "visible": visible,
                "points": values,
                "admit": admit,
                "neighbor": bool(mask is not None and used),
                "counts": count,
                "center": centers,
                "core": bool(r.center and visible),
                "corr": round(float(r.corr[12]), 3)
                if visible and r.masks[0].any()
                else None,
                "green": r.signal(2) if visible else None,
            }
    return {
        **geo,
        "rows": rows,
        "zones": [np.flatnonzero(q).tolist() for q in [*QUADS, CORE]],
    }


def render(data, path, dest):
    media = quote(os.path.relpath(path, dest.parent), safe="/.")
    source = Path(__file__).with_name("Mapa.in.html").read_text()
    text = source.replace("@@MEDIA@@", media).replace(
        "@@DATA@@", json.dumps(data, allow_nan=False, separators=(",", ":"))
    )
    private_text(dest, text)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    if (
        args.dest.suffix.lower() != ".html"
        or args.video.resolve() == args.dest.resolve()
    ):
        p.error("La salida debe ser otro archivo HTML.")
    render(summarize(args.video, locate(args.video)), args.video, args.dest)
