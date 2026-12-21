"""Banco local de video. No exporta píxeles ni identificadores."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2 as cv
import numpy as np
from fuentes230 import ANCHORS, clips, palms

from registro238 import Register
from simular235 import TIMES, compress, pairs

cv.setNumThreads(1)


def read(reader, frame):
    base = reader.track(frame)
    new = reader.refine(frame, *base)
    return [(pts, reader.color(frame, pts, mask)) for pts, mask in (base, new)]


def encode(ref, operator, index, seed):
    truth = np.zeros((len(TIMES), 2))
    samples = []
    for k, (t90, glove, observations) in enumerate(pairs(ref, operator, index, seed)):
        samples.append(observations)
        truth[k] = [observations[i][0].signal for i in range(2)]
    # Cuatro trayectorias y un cambio de dedo después del reposo.
    raw = np.stack(
        [
            np.stack([ref] + [s[i][j].bgr for s in samples])
            for i in range(2)
            for j in range(2)
        ]
        + [
            np.stack(
                [ref]
                + [
                    s[0][k % 2].bgr if k > 0 else ref
                    for k, (_, _, s) in enumerate(
                        pairs(operator, ref, index, seed + 1300)
                    )
                ]
            )
        ]
    )
    rows = np.full((2, len(TIMES), 2, 2, 2, 4), np.nan)
    control = np.zeros((2, len(TIMES), 2), bool)
    for codec, videos in enumerate([raw, compress(raw)]):
        assert np.array_equal(videos[:, 0], np.repeat(videos[:1, 0], 5, axis=0))
        same = np.flatnonzero(truth[:, 0] == truth[:, 1]) + 1
        assert np.array_equal(videos[:2, same], videos[2:4, same])
        for n, frames in enumerate(videos):
            reader = Register(frames[0], ANCHORS)
            for k, frame in enumerate(frames[1:]):
                for j, (pts, color) in enumerate(read(reader, frame)):
                    if color is None:
                        continue
                    if n == 4:
                        control[codec, k, j] = True
                        continue
                    stop, glare = divmod(n, 2)
                    case = samples[k][stop][glare]
                    errors = np.linalg.norm(pts - case.xy, axis=1)
                    rows[codec, k, stop, glare, j] = [
                        np.median(errors),
                        np.max(errors),
                        *color,
                    ]
    return rows, truth, t90, glove, control


def field(frames):
    """Concordancia de la trayectoria ante un reflejo adicional sobre el video real."""
    frames = np.stack(
        [cv.resize(f, (96, 144), interpolation=cv.INTER_AREA) for f in frames]
    )
    ref = frames[0]
    readers = [Register(ref, ANCHORS) for _ in range(2)]
    yy, xx = np.indices(ref.shape[:2])
    rows = np.full((6, 2, 2, 4), np.nan)
    for i, frame in enumerate(frames[1:]):
        glare = 0.22 * np.exp(-(((xx - 37 - 4 * i) / 10) ** 2) - ((yy - 43) / 8) ** 2)
        alt = np.clip((frame / 255) ** 2.2 + glare[..., None] * [0.89, 1, 1.07], 0, 1)
        alt = np.rint(255 * alt ** (1 / 2.2)).astype("u1")
        for j, f in enumerate((frame, alt)):
            for m, (pts, color) in enumerate(read(readers[j], f)):
                if color is not None:
                    rows[i, j, m] = [*pts[0], *color]
    return rows


def one(args):
    return encode(*args)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("dest", type=Path)
    p.add_argument("--set", choices=["piloto", "prueba", "video"], required=True)
    p.add_argument("--limit", type=int)
    p.add_argument("--seed", type=int, default=235624)
    args = p.parse_args()
    if args.set == "video":
        np.savez_compressed(args.dest, field=np.stack([field(f) for f in clips()]))
    else:
        pilot = args.set == "piloto"
        images = list(palms(pilot))
        jobs = [
            (
                src,
                images[(i + 1) % len(images)],
                i,
                args.seed + i + (0 if pilot else 10000),
            )
            for i, src in enumerate(images)
        ][: args.limit]
        with ProcessPoolExecutor(2) as pool:
            result = []
            for row in pool.map(one, jobs):
                result.append(row)
                print(len(result), end=" ", flush=True)
        np.savez_compressed(
            args.dest,
            **{
                k: np.stack(v)
                for k, v in zip(
                    ("scores", "truth", "t90", "glove", "swap"),
                    zip(*result),
                    strict=True,
                )
            },
        )
