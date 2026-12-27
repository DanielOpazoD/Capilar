"""Auditoría por manos. Las coordenadas reales se abren solo aquí, después de inferir."""

import json
import sys

import numpy as np

from banco67 import ROOT, save
from inferir67 import recover
from registro67 import register
from trayectoria67 import clock, retrospective


def dist(a, b):
    return np.linalg.norm(a - b, axis=-1)


def summary(items):
    if not items:
        return None
    x = np.concatenate([np.asarray(u).reshape(-1) for u in items])
    return dict(
        n=len(x), mean=float(x.mean()), median=float(np.median(x)), p90=float(np.quantile(x, 0.9))
    )


def score(name, crop=False):
    with (ROOT / (name + ".json")).open() as f:
        data = json.load(f)
    records = []
    byzone = []
    alarms = []
    seen = np.zeros(4, dtype=int)
    pairs = []
    for i, (seed, z, q, offset) in enumerate(recover(name, crop)):
        row = data[6 * i]
        assert row["seed"] == seed and row["case"] == "lento"
        with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as a:
            rgb = a["rgb"][0, offset:]
            gt = a["z"][0, offset:]
            g = a["g"][0, offset:]
            clocktime = clock(len(a["g"][0]), row["fps"])[offset:]
        clocktime -= clocktime[0]
        start, k, retro = retrospective(q[0], z[0], clocktime)
        mean = z[0].mean(0)
        raw = mean[:, :, :2]
        xy, support = register(rgb, z[0], q[0], clocktime)
        reported = mean[:, :, 2] >= 0.5
        true = gt[:, :, 2] >= 0.5
        seen += np.array(
            [
                (reported & true).sum(),
                (reported & ~true).sum(),
                (~reported & true).sum(),
                (~reported & ~true).sum(),
            ]
        )
        t = g[:, 1]
        clear = t >= row["release"]
        j = int(np.flatnonzero(clear)[0])
        compare = true & clear[:, None]
        error = dist(xy, gt[:, :, :2])
        frozen = dist(xy[j], gt[:, :, :2])
        drift = dist(gt[j, :, :2], gt[:, :, :2])
        ids = dist(xy[:, :, None, :], gt[:, None, :, :2]).argmin(2)
        swaps = ids != np.arange(13)[None]
        local = mean[:, :, 3] - gt[:, :, 3]
        a = {
            "e": error[compare],
            "raw": dist(raw, gt[:, :, :2])[compare],
            "rawLate": dist(raw, gt[:, :, :2])[t >= 6][compare[t >= 6]],
            "outlier": (error[compare] > 5.0).astype(float),
            "rawOutlier": (dist(raw, gt[:, :, :2])[compare] > 5.0).astype(float),
            "still": frozen[compare],
            "move": drift[compare],
            "ids": swaps[compare].astype(float),
            "missing": (~reported)[compare].astype(float),
            "early": error[j : j + 4][compare[j : j + 4]],
            "late": error[t >= 6][compare[t >= 6]],
            "local": abs(local[compare]),
            "end": abs(local[t >= 6][compare[t >= 6]]),
            "localRelative": abs((local - local.mean(-1, keepdims=True))[compare]),
            "spreadTruth": abs((gt[:, :, 3] - gt[:, :, 3].mean(-1, keepdims=True))[compare]),
            "initial": None,
            "onset": None,
            "stopBias": None,
            "nullSignal": None,
        }
        if start is not None:
            a["onset"] = abs(start + t[0])
            if not crop:
                a["initial"] = dist(retro[0, :, :2], gt[0, :, :2])
        if not crop:
            late = t >= row["T"] + 0.25
            if late.any():
                a["stopBias"] = q[1, :, late, 3].mean(-1) - 0.105
            a["nullSignal"] = z[4, :, clear, :, 4].mean(axis=(1, 2))
            h = data[6 * i + 1]["shared"]
            pairs.append(
                dict(
                    same=float(np.max(abs(q[0, :, :h] - q[1, :, :h]))),
                    gap=float(q[0, :, -1, 1].mean() - q[1, :, -1, 1].mean()),
                )
            )
        byzone.append(np.array([error[:, j][compare[:, j]].mean() for j in range(13)]))
        records.append(a)
        alarms.append([seed, start, float(-t[0])])
    result = {k: summary([v[k] for v in records if v[k] is not None]) for k in records[0]}
    tp, fp, fn, tn = seen
    result.update(
        hands=len(records),
        onsets=sum(r[1] is not None for r in alarms),
        visibleDice=float(2 * tp / (2 * tp + fp + fn)),
        specificityHidden=float(tn / (tn + fp)) if tn + fp else None,
        perZone=np.stack(byzone).mean(0).tolist(),
    )
    if pairs:
        result["pairs"] = dict(
            n=len(pairs),
            maxBefore=max(p["same"] for p in pairs),
            largerEnd=sum(p["gap"] > 0 for p in pairs),
            gap=sum(p["gap"] for p in pairs) / len(pairs),
        )
        assert result["pairs"]["maxBefore"] < 0.0001
    save(ROOT / (name + ("-recorte" if crop else "-rastreo") + ".json"), result)
    print(
        name,
        crop,
        result["onsets"],
        result["e"],
        result["still"],
        result["onset"],
        result.get("pairs"),
        flush=True,
    )
    return result


if __name__ == "__main__":
    for k in sys.argv[1:]:
        score(k.removeprefix("corte-"), k.startswith("corte-"))
