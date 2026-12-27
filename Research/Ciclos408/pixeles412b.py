"""Auditar la primera diferencia YUV entre recuperaciones y sus controles pareados."""

import json
from collections import defaultdict
from hashlib import sha256

from banco412 import GROUPS, ROOT
from pruebas412b import HERE, RANGES, audit


def first_visible(a, b):
    """Comparar YUV por cuadro hasta la primera diferencia en un par de películas."""
    import av
    import numpy as np

    def decode(r):
        path = ROOT / "clips" / (r["key"] + ".mp4")
        assert sha256(path.read_bytes()).hexdigest() == r["sha"]
        with av.open(str(path)) as src:
            stream = src.streams.video[0]
            stream.cctx.thread_count = 1
            assert stream.average_rate == 30
            assert stream.frames == round(30 * r["start"]) + 301
            for i, frame in enumerate(src.decode(stream)):
                assert (
                    frame.pts * frame.time_base * 30 == i
                    and frame.format.name == "yuv420p"
                )
                yield frame.to_ndarray()
            assert i + 1 == stream.frames

    assert a["T"] and b["case"] == "detenida" and a["start"] == b["start"]
    assert a["feed"] != b["feed"]
    start = round(a["start"] * 30)
    h = sha256()
    for i, (x, y) in enumerate(zip(decode(a), decode(b), strict=True)):
        assert x.shape == y.shape
        if not np.array_equal(x, y):
            assert a["sha"] != b["sha"]
            return i - start, None
        h.update(x.tobytes())
    return None, h.hexdigest()


def pixels():
    assert audit() == json.loads((HERE / "Banco412b.json").read_text())
    checks = []
    for seeds in GROUPS.values():
        for seed in seeds:
            rs = json.loads((ROOT / f"meta/{seed}.json").read_text())
            groups = defaultdict(dict)
            for r in rs:
                if r["case"] == "nula":
                    continue
                idx = tuple(r[k] for k in ("seed", "family", "light", "motion", "crf"))
                groups[idx][r["case"]] = r
            assert len(groups) == 8
            for group in groups.values():
                a = group["llega"]
                b = group["detenida"]
                first, digest = first_visible(a, b)
                hit = round(a["T"] * 30)
                assert first is None or first >= 0
                checks.append(
                    {
                        "key": a["key"],
                        "control": b["key"],
                        "T": a["T"],
                        "crf": a["crf"],
                        "seed": seed,
                        "family": a["family"],
                        "light": a["light"],
                        "motion": a["motion"],
                        "contrast": a["contrast"],
                        "glove": a["glove"],
                        "limit": b["limit"],
                        "sameFile": a["sha"] == b["sha"],
                        "sameMovie": first is None,
                        "sameThroughT90": first is None or first > hit,
                        "sameThroughT90Half": first is None or first > hit + 15,
                        "sameThroughT90One": first is None or first > hit + 30,
                        "sameThrough8": first is None or first > 240,
                        "sameThroughWindow": first is None or first > 297,
                        "firstDifferentFrame": first,
                        "identicalYUV": digest,
                    }
                )
            print(len(checks), flush=True)
    assert len(checks) == 384

    def summary(rows):
        return {
            "n": len(rows),
            "hands": len({r["seed"] for r in rows}),
            **{k: sum(r[k] for r in rows) for k in rows[0] if k.startswith("same")},
        }

    report = {"all": summary(checks)}
    for name, (lo, hi) in RANGES.items():
        sub = [r for r in checks if lo <= r["T"] < hi]
        assert len(sub) == 96 and len({r["seed"] for r in sub}) == 12
        report[name] = {
            "all": summary(sub),
            "crf": {
                str(c): summary([r for r in sub if r["crf"] == c]) for c in (18, 28)
            },
        }
        assert all(row["n"] == 48 for row in report[name]["crf"].values())
    for k in ("crf", "family", "light", "motion", "contrast", "limit", "glove"):
        report[k] = {
            str(v): summary([r for r in checks if r[k] == v])
            for v in sorted({r[k] for r in checks})
        }
    (HERE / "Pixeles412b.json").write_text(
        json.dumps({"summary": report, "pairs": checks}, allow_nan=False, indent=1)
        + "\n"
    )
    print(report["crf"])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    pixels()
