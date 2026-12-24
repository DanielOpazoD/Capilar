"""Repetir el RGB de examen y réplica CRF 28 a CRF 18 en una carpeta aislada."""

import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from banco444 import GROUPS, ROOT, design, validate

WORK = ROOT.parent / "codec444"
HERE = Path(__file__).resolve().parent
SEEDS = [
    s for tag in ("examen", "replica") for s in GROUPS[tag] if design(s)["crf"] == 28
]


def init():
    import escenas366 as s

    s.SETS = GROUPS
    s.B = WORK
    s.init()


def repeat(seed):
    import banco69
    from banco323 import g
    from banco354 import curve
    from factorial362 import Branch

    data = validate(seed)[:4]
    p = design(seed)
    assert p["tag"] != "desarrollo" and p["crf"] == 28
    first = GROUPS[p["tag"]].start
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    cfg.update(hand=seed, arm90=p["arm"], exposure81=1.0, crf=28)
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    proofs = []
    for x in data:
        stop = x["case"] == "detenida"
        r = dict(
            cfg,
            goal=x["T"],
            virtual=p["goal"],
            tissue81=x["contrast"],
            family=x["family"],
            case="parada" if stop else "lento",
            mode="brusca" if stop else "completa",
            soft=0.0,
            ceiling=1 - x["limit"] if stop else 0,
            neighbor=x["neighbor"],
            key=x["key"],
        )
        key = x["light"], x["motion"], 18
        path = WORK / "clips" / (x["key"] + ".mp4")
        assert (
            path.resolve().parent == (WORK / "clips").resolve()
            and path.resolve().parent != (ROOT / "clips").resolve()
        )
        pipe = Branch({key: path}, h.rest.shape, n, seed, pos, tag="examen")
        pipe.rates = [18]
        cam = b.sim.Shade(r, h)
        cam.refine = True
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
        ):
            b.paint(h, r, WORK / "clips", cam, curve)
        assert (
            pipe.index == n + 301
            and pipe.raw.hexdigest() == x["raw"]
            and pipe.feed[key].hexdigest() == x["feed"]
        )
        proofs.append(
            {
                "key": x["key"],
                "feed": x["feed"],
                "sha28": x["sha"],
                "sha18": sha256(path.read_bytes()).hexdigest(),
            }
        )
    (WORK / f"{seed}.json").write_text(json.dumps(proofs))
    return seed


def render_all():
    assert len(SEEDS) == 32
    (WORK / "clips").mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for s in pool.map(repeat, SEEDS):
            print(s, flush=True)


def compare(seed):
    import numpy as np

    import pixeles444

    proofs = json.loads((WORK / f"{seed}.json").read_text())
    rows = validate(seed)[:4]
    for x, z in zip(rows, proofs, strict=True):
        assert (x["key"], x["sha"], x["feed"]) == (z["key"], z["sha28"], z["feed"])
        assert (
            z["sha18"]
            == sha256((WORK / "clips" / (x["key"] + ".mp4")).read_bytes()).hexdigest()
        )
    result = []
    for j in range(2):
        a, b = rows[j], rows[j + 2]
        t = round(a["T"] * 30)
        start = round(a["start"] * 30)
        assert a["neighbor"] == b["neighbor"] == bool(j)
        record = {
            "seed": seed,
            "key": a["key"],
            "control": b["key"],
            "neighbor": a["neighbor"],
            "crossFrame": t,
        }
        for level, folder in ((28, ROOT), (18, WORK)):
            first = None
            pixels = []
            with patch.object(pixeles444, "ROOT", folder):
                for i, (x, y) in enumerate(
                    zip(pixeles444.decode(a), pixeles444.decode(b), strict=True)
                ):
                    k = i - start
                    if first is None and not np.array_equal(x, y):
                        first = k
                    if t <= k < t + 15:
                        h = 2 * x.shape[0] // 3
                        pixels.append(np.abs(x[:h].astype("int16") - y[:h]) >= 2)
                    if first is not None and len(pixels) == 15:
                        break
            assert len(pixels) == 15
            record[str(level)] = {
                "first": first,
                "throughT90": first is None or first > t,
                "stableY2": float((np.stack(pixels).sum(axis=0) >= 8).mean()),
            }
        result.append(record)
    return result, proofs


def summarize(data):
    import statistics

    return {
        "pairs": len(data),
        "hands": len({r["seed"] for r in data}),
        "equal28": sum(r["28"]["throughT90"] for r in data),
        "equal18": sum(r["18"]["throughT90"] for r in data),
        "rescued": sum(
            r["28"]["throughT90"] and not r["18"]["throughT90"] for r in data
        ),
        "lost": sum(r["18"]["throughT90"] and not r["28"]["throughT90"] for r in data),
        "stable28": sum(r["28"]["stableY2"] > 0 for r in data),
        "stable18": sum(r["18"]["stableY2"] > 0 for r in data),
        "medianEarlierFrames": statistics.median(
            r["28"]["first"] - r["18"]["first"]
            for r in data
            if all(r[k]["first"] is not None for k in ("18", "28"))
        ),
    }


def compare_all():
    reference = {
        r["key"]: r
        for r in json.loads((HERE / "Pixeles444.json").read_text())["pairs"]
        if r["change"] == "detenida" and r["seed"] in SEEDS
    }
    paired = []
    hashes = []
    with ProcessPoolExecutor(3) as pool:
        for pairs, proofs in pool.map(compare, SEEDS):
            paired.extend(pairs)
            hashes.extend(proofs)
    assert len(paired) == len(reference) == 64 and len(hashes) == 128
    assert all(reference[r["key"]]["firstFrame"] == r["28"]["first"] for r in paired)
    data = {
        "summary": summarize(paired),
        "main": summarize([r for r in paired if not r["neighbor"]]),
        "stress": summarize([r for r in paired if r["neighbor"]]),
        "pairs": paired,
        "proofs": hashes,
    }
    (HERE / "Codec444.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(data["summary"], flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or sys.argv[1] not in ("render", "compare"):
        raise ValueError("Indicar render o compare con aserciones activas")
    if sys.argv[1] == "render":
        render_all()
    else:
        compare_all()
