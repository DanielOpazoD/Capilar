"""Only variables available for a single movie. No filename or clinical labels."""

import numpy as np
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build" / "r77"
GRID = 0.5 + np.arange(38) * 0.25


def optical(x):
    c, r, s = x[..., :3], x[..., 3:6], x[..., 6:9]
    a = []
    for v in (c - s, c - r, x[..., 18:20]):
        baseline = v[:, :4].mean(1, keepdims=True)
        power = (baseline**2).sum(-1)
        projection = (baseline * v).sum(-1) / (power + 12)
        noise = np.std(np.diff(v, axis=1), axis=(1, 2, 3))
        a.extend([power.mean((1, 2)) ** 0.5 / (noise + 0.5), noise])
        for y in (projection[:, :, :5], projection[:, :, 5:]):
            u = np.median(y, 2)
            a.extend(
                [
                    u.mean(1),
                    u[:, -4:].mean(1),
                    u[:, -4:].mean(1)
                    - (u[:, -10:-6] if u.shape[1] >= 10 else u[:, :2]).mean(1),
                    u.min(1),
                    np.std(y[:, -4:], axis=(1, 2)),
                    (u < 0.1).mean(1),
                ]
            )
        a.append(
            abs(projection[:, :, :5].mean(2) - projection[:, :, 5:].mean(2)).mean(1)
        )
    return np.stack(a, 1)


def scalars(q, x, d, j, z, route):
    a = []
    for obj, keys in [
        (q, "drop regions clip stable quality delta initial noise snr legacy"),
        (x, "t direct distribution width rb green rgb evidence upper probability"),
        (d, "t slow vote remain upper width joint"),
        (j, "z minZ end floor upper"),
        (
            z,
            "t slow general fail vote remain low upper width joint terminal light gradient shape center edge dispersion split floor tail maxTail minVote minShape minMap maxUpper maxTime probability spread",
        ),
        (route, "pick t mix"),
    ]:
        a.extend(obj[k] for k in keys.split())
    for key in ("clock", "weights", "error"):
        a.extend(z[key])
    return a


def describe(prob):
    p = prob[:, :38]
    mass = p.sum(1)
    c = p / np.maximum(mass[:, None], 1.0e-12)
    cm = c.cumsum(1)
    mean = c @ GRID
    median = GRID[(cm >= 0.5).argmax(1)]
    window = cm[:, 3:] - np.pad(cm[:, :-4], ((0, 0), (1, 0)))
    best = GRID[window.argmax(1)] + 0.375
    return np.column_stack(
        [
            mass,
            mean,
            median,
            best,
            window.max(1),
            np.sqrt((c * (GRID - mean[:, None]) ** 2).sum(1)),
            cm[:, 21],
            cm[:, 29],
            p.max(1),
        ]
    )


def summarize(p):
    # [N,27,39], same zone views and families as in train
    blocks = [describe(p.mean(1))]
    for axis in (1, 3, 9):
        for i in range(3):
            blocks.append(describe(p[:, np.arange(27) // axis % 3 == i].mean(1)))
    return np.hstack(blocks)


def batch(rows, x, p=None):
    a = np.asarray(
        [
            scalars(*[r[k] for k in ("q", "x", "d", "judge", "z", "route")])
            for r in rows
        ],
        float,
    )
    assert len(x) == len(rows)
    return np.column_stack(
        [a, optical(x.astype("f"))] + ([] if p is None else [summarize(p)])
    )


def records(g):
    return json.loads((HOME / "datos" / (g + ".json")).read_text())


def aligned(rows):
    sub = sorted((r for r in rows if r["z"]), key=lambda r: r["index"])
    assert [r["index"] for r in sub] == list(range(len(sub)))
    return sub
