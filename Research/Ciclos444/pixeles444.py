"""Separación tras H.264 mediante comparación de toda la imagen YUV a 30 fps."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

from banco444 import CASES, GROUPS, ROOT, validate

HERE = Path(__file__).resolve().parent


def decode(row):
    import av

    with av.open(str(ROOT / "clips" / (row["key"] + ".mp4"))) as src:
        stream = src.streams.video[0]
        stream.cctx.thread_count = 1
        assert stream.average_rate == 30
        assert stream.frames == round(row["start"] * 30) + 301
        for i, frame in enumerate(src.decode(stream)):
            assert frame.pts * frame.time_base * 30 == i
            assert frame.format.name == "yuv420p"
            yield frame.to_ndarray()
        assert i + 1 == stream.frames


def audit(seed):
    import numpy as np

    rows = validate(seed)
    tag = next(t for t, ids in GROUPS.items() if seed in ids)
    start = round(rows[0]["start"] * 30)
    assert all(round(r["start"] * 30) == start for r in rows)
    # Cuatro pares de desenlace, tres intervenciones sobre el dedo vecino.
    pairs = [(0, 2), (1, 3), (0, 4), (1, 5), (0, 1), (2, 3), (4, 5)]
    first = dict.fromkeys(pairs)
    for i, frames in enumerate(zip(*(decode(r) for r in rows), strict=True)):
        for key in pairs:
            a, b = key
            if first[key] is None and not np.array_equal(frames[a], frames[b]):
                first[key] = i - start
        if all(v is not None for v in first.values()):
            break
    records = []
    for (a, b), frame in first.items():
        x, y = rows[a], rows[b]
        if x["sha"] == y["sha"]:
            assert frame is None
        if x["case"] != y["case"] and y["case"] == "detenida":
            assert frame is None or frame >= 0
        records.append(
            {
                "seed": seed,
                "tag": tag,
                "case": x["case"],
                "neighbor": x["neighbor"],
                "change": y["case"] if x["case"] != y["case"] else "neighbor",
                "key": x["key"],
                "control": y["key"],
                "firstFrame": frame,
                "T": x["T"],
                "limit": y["limit"],
                "crf": x["crf"],
                "sameMovie": frame is None,
                "sameFile": x["sha"] == y["sha"],
            }
        )
    return records


def summarize(rr):
    return {
        "pairs": len(rr),
        "sameFile": sum(r["sameFile"] for r in rr),
        "sameMovie": sum(r["sameMovie"] for r in rr),
        **{
            f"through{offset}": sum(
                r["firstFrame"] is None or r["firstFrame"] > round(30 * r["T"]) + offset
                for r in rr
            )
            for offset in (0, 15, 30, 45)
            if all(r["T"] is not None for r in rr)
        },
    }


def run():
    with ProcessPoolExecutor(3) as pool:
        rows = [
            r
            for rr in pool.map(audit, [s for seeds in GROUPS.values() for s in seeds])
            for r in rr
        ]
    assert len(rows) == 88 * 7
    result = {}
    for tag in GROUPS:
        for change in ("detenida", "nula", "neighbor"):
            for arm in (False, True) if change != "neighbor" else CASES:
                group = [
                    r
                    for r in rows
                    if r["tag"] == tag
                    and r["change"] == change
                    and r["case" if change == "neighbor" else "neighbor"] == arm
                ]
                assert len(group) == len(GROUPS[tag])
                result[f"{tag}/{change}/{arm}"] = summarize(group)
    result["proof"] = sha256(
        "".join(
            (ROOT / "meta" / f"{s}.json").read_text()
            for ids in GROUPS.values()
            for s in ids
        ).encode()
    ).hexdigest()
    print(json.dumps(result, indent=2))
    (HERE / "Pixeles444.json").write_text(
        json.dumps({"summary": result, "pairs": rows}, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    run()
