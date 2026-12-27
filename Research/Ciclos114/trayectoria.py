"""¿Es estable el seguimiento al cambiar sólo la luz al final de un par?"""

import json, hashlib
from pathlib import Path
import numpy as np
import torch
from inferir67 import load, run
from reposo69 import decode, points, segment, GRID

here = Path(__file__).resolve().parent
root = here.parents[1] / "build/ciclos114/deriva/reto"


def pair(models, seed, slot):
    rows = json.loads((root / f"{seed}.json").read_text())
    tracks = []
    clips = []
    stats = []
    for i in (slot, slot + 2):
        row = rows[i]
        p = root / "clips" / (row["key"] + ".mp4")
        assert hashlib.sha256(p.read_bytes()).hexdigest() == row["sha"]
        t, x = decode(p)
        seg = segment(t, x)
        assert isinstance(seg, dict)
        z, q = run(models, x[seg["ids"]][None])
        ans = points(t, x, seg, z[0], q[0], hz=30)
        tracks.append(None if isinstance(ans, str) else ans["xy"])
        vis = z[0, :, :, :, 2].mean(0).mean(1)
        clips.append((t, x, seg["ids"], vis))
        stats.append(
            dict(
                key=row["key"],
                result=ans if isinstance(ans, str) else "perfil",
                start=float(seg["start"]),
                n=len(vis[15:]),
                visible=int((vis[15:] > 0.55).sum()),
                failedTimes=[round(float(v), 3) for v in GRID[15:][vis[15:] <= 0.55]],
                visibility=np.round(vis.astype(float), 5).tolist(),
            )
        )
    (t, x, ids, v), (t1, y, jds, w) = clips
    assert np.array_equal(t, t1)
    first = np.flatnonzero((x != y).reshape(len(t), -1).any(1))[0]
    before = (ids < first) & (jds < first)
    data = dict(
        case=seed,
        slot=slot,
        series=stats,
        firstDifferentFrame=int(first),
        firstDifferentAfterRelease=float(t[first] - rows[slot]["start"]),
        matchingSampling=bool(np.array_equal(ids, jds)),
        nBefore=int(before.sum()),
        maxChangeBefore=float(np.max(np.abs(v[before] - w[before]))),
        grid=np.round(GRID.astype(float), 4).tolist(),
    )

    data["peakCenter"] = None
    if all(a is not None for a in tracks) and data["matchingSampling"]:
        shifts = np.linalg.norm(tracks[0][15:] - tracks[1][15:], axis=-1)
        data["peakCenter"] = float(shifts[:, 0].max())
        data["peakAny"] = float(shifts.max())
        data["meanAll"] = float(shifts.mean())
    return data


def audit():
    torch.set_num_threads(1)
    models = [load(i, "cpu") for i in range(3)]
    pairs = [pair(models, j, s) for j in range(5300001, 5300049) for s in (0, 1)]
    stats = {}
    for label, subset in [
        ("all", pairs),
        ("crossing", pairs[::2]),
        ("stop", pairs[1::2]),
    ]:
        valid = [s for s in subset if s["peakCenter"] is not None]
        flips = [
            s
            for s in subset
            if (s["series"][0]["result"] == "perfil")
            != (s["series"][1]["result"] == "perfil")
        ]
        stats[label] = dict(
            n=len(subset),
            flips=len(flips),
            valid=len(valid),
            samplingDiff=sum(not s["matchingSampling"] for s in subset),
            maxVisibilityChangeBefore=max(s["maxChangeBefore"] for s in subset),
            centerOver1=sum(s["peakCenter"] > 1 for s in valid),
            anyOver1=sum(s["peakAny"] > 1 for s in valid),
            peakCenterQuantiles=np.quantile(
                [s["peakCenter"] for s in valid], [0.5, 0.9, 1]
            ).tolist(),
            peakAnyQuantiles=np.quantile(
                [s["peakAny"] for s in valid], [0.5, 0.9, 1]
            ).tolist(),
        )
    print(stats)
    (here / "r118/Trayectoria.json").write_text(
        json.dumps(dict(summary=stats, pairs=pairs), indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    audit()
