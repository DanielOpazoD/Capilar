"""Qué cambia entre el cruce y su control tras H.264. Sin usar datos de los lectores."""

import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import av
import numpy as np

from banco400 import GROUPS, ROOT, verify_identity

HERE = Path(__file__).resolve().parent


def decode(r):
    path = ROOT / "clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    with av.open(str(path)) as source:
        video = source.streams.video[0]
        video.cctx.thread_count = 1
        assert video.average_rate == 30 and video.frames == round(30 * r["start"]) + 301
        frames = np.empty(
            (video.frames, video.cctx.width * video.cctx.height * 3 // 2), np.uint8
        )
        count = 0
        for frame in source.decode(video):
            assert (
                frame.format.name == "yuv420p"
                and frame.pts * frame.time_base * 30 == count
            )
            frames[count] = frame.to_ndarray().reshape(-1)
            count += 1
        assert count == len(frames)
    return frames


def measure(a, b):
    assert a["T"] and b["case"] == "detenida" and a["start"] == b["start"]
    assert a["feed"] != b["feed"]
    x, y = decode(a), decode(b)
    assert x.shape == y.shape
    y_size = x.shape[1] * 2 // 3
    start = round(30 * a["start"])
    hit = start + round(30 * a["T"])
    assert hit + 15 <= len(x) and start + 297 < len(x)
    delta = np.maximum(x, y) - np.minimum(x, y)
    luma, chroma = delta[:, :y_size], delta[:, y_size:]
    ydiff = np.any(luma, axis=1)
    cdiff = np.any(chroma, axis=1)
    anydiff = ydiff | cdiff
    return {
        "seed": a["seed"],
        "key": a["key"],
        "control": b["key"],
        "T": a["T"],
        "limit": b["limit"],
        "family": a["family"],
        "light": a["light"],
        "motion": a["motion"],
        "crf": a["crf"],
        "contrast": a["contrast"],
        "sameFile": a["sha"] == b["sha"],
        "sameMovie": not anydiff.any(),
        "sameThrough8": not anydiff[: start + 241].any(),
        "sameThroughWindow": not anydiff[: start + 298].any(),
        "sameThroughT90": not anydiff[: hit + 1].any(),
        "sameThroughT90Half": not anydiff[: hit + 16].any(),
        "firstDifferentFrame": int(np.argmax(anydiff)) - start
        if anydiff.any()
        else None,
        "sameChromaMovie": not cdiff.any(),
        "samePost": not anydiff[hit:].any(),
        "sameChromaPost": not cdiff[hit:].any(),
        "sameHalf": not anydiff[hit : hit + 15].any(),
        "sameUntilHalf": not anydiff[: hit + 15].any(),
        "sameChromaHalf": not cdiff[hit : hit + 15].any(),
        "sameLast": not anydiff[-15:].any(),
        "sameChromaLast": not cdiff[-15:].any(),
        "differentAtBaseline": bool(anydiff[:start].any()),
        "postY": float(luma[hit:].mean()),
        "postC": float(chroma[hit:].mean()),
        "postCfraction": float(np.count_nonzero(chroma[hit:]) / chroma[hit:].size),
        "nPost": len(x) - hit,
    }


def summary(rows):
    return {
        "n": len(rows),
        "hands": len({r["seed"] for r in rows}),
        **{
            k: sum(r[k] for r in rows)
            for k in rows[0]
            if k.startswith("same") or k == "differentAtBaseline"
        },
        **{
            k: float(np.median([r[k] for r in rows]))
            for k in ("postY", "postC", "postCfraction")
        },
    }


def run():
    verify_identity()
    checks = []
    for seeds in GROUPS.values():
        for seed in seeds:
            rr = json.loads((ROOT / f"meta/{seed}.json").read_text())
            pairs = defaultdict(dict)
            for r in rr:
                if r["case"] != "nula":
                    idx = tuple(r[k] for k in ("family", "light", "motion", "crf"))
                    pairs[idx][r["case"]] = r
            assert len(pairs) == 8
            checks.extend(measure(v["llega"], v["detenida"]) for v in pairs.values())
            print(seed, len(checks), flush=True)
    assert len(checks) == 384
    assert sum(r["sameFile"] for r in checks) == len(
        json.loads((HERE / "Banco400b.json").read_text())["duplicates"]
    )
    for r in checks:
        assert not r["sameFile"] or r["sameMovie"]
        assert not r["sameMovie"] or r["sameThroughWindow"]
        assert not r["sameThroughWindow"] or r["sameThrough8"]
        assert not r["sameThroughT90Half"] or r["sameUntilHalf"]
        assert not r["sameUntilHalf"] or r["sameThroughT90"]
        assert r["sameThrough8"] == (
            r["firstDifferentFrame"] is None or r["firstDifferentFrame"] > 240
        )
    groups = {"all": summary(checks)}
    for name, late in [("target", False), ("late", True)]:
        sub = [r for r in checks if (r["T"] >= 8) == late]
        assert len(sub) == 192
        groups[name] = {
            "all": summary(sub),
            "crf": {
                str(c): summary([r for r in sub if r["crf"] == c]) for c in (18, 28)
            },
        }
    for k in ("crf", "family", "light", "motion", "contrast", "limit"):
        groups[k] = {
            str(v): summary([r for r in checks if r[k] == v])
            for v in sorted({r[k] for r in checks})
        }
    report = {"summary": groups, "pairs": checks}
    (HERE / "Pixeles400b.json").write_text(
        json.dumps(report, allow_nan=False, indent=1) + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    run()
