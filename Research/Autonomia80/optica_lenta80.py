"""Extensión a los índices 2 y 3 de las mismas manos. Reutiliza la cámara congelada."""

import argparse
import json
from itertools import islice
from pathlib import Path
from unittest.mock import patch
import optica80 as sim
from optica_auditoria80 import paired

HERE = Path(__file__).resolve().parent
TARGET = sim.ROOT / "luzlenta"


def work(name, seed):
    f = TARGET / f"{seed}.json"
    if f.exists():
        return
    meta = json.loads((sim.ROOT / name / f"{seed}.json").read_text())[2:4]
    assert 6 <= meta[0]["T"] <= 9.5 and meta[1]["T"] is None
    it = iter(islice(sim.series(name, seed), 2, 4))
    r, h, _, _ = next(it)
    q = next(it)[0]
    for a, b in zip((r, q), meta, strict=True):
        assert a["key"] == b["key"] and a["start"] == b["start"] and a["goal"] == b["T"]
    for k in (
        "start",
        "release",
        "pressure",
        "tilt",
        "phi62",
        "depth62",
        "zoom51",
        "roll51",
    ):
        assert q[k] == r[k]
    masks, atlas = sim.relief(r, h, seed)
    rows = []
    clips = []
    with patch.object(sim, "DEST", TARGET):
        for src in meta:
            output, diag = sim.process(name, seed, src, masks)
            clips.append(diag)
            rows.extend(output)
    sim.save(f, dict(rows=rows, clipStressRGB=clips, atlas=atlas))


def merge():
    files = [TARGET / f"{seed}.json" for _, seed in sim.SEEDS]
    if not all(f.exists() for f in files):
        return
    rows = [row for f in files for row in json.loads(f.read_text())["rows"]]
    assert len(rows) == len(set(x["key"] for x in rows)) == 96
    assert all(
        sim.sha(TARGET / "clips" / (x["key"] + ".mp4")) == x["sha"] for x in rows
    )
    sim.save(sim.ROOT / "luzlenta.json", rows)


def check():
    fast = json.loads((sim.ROOT / "optica.json").read_text())
    rows = json.loads((sim.ROOT / "luzlenta.json").read_text())
    assert set(x["key"] for x in fast).isdisjoint(x["key"] for x in rows)
    times = []
    results = []
    for name, seed in sim.SEEDS:
        original = sim.ROOT / name
        src = json.loads((original / f"{seed}.json").read_text())[2:4]
        case = [r for r in rows if r["seed"] == seed]
        assert len(case) == 6
        assert (
            json.loads((TARGET / f"{seed}.json").read_text())["atlas"]
            == json.loads((sim.DEST / f"{seed}.json").read_text())["atlas"]
        )
        times.append(src[0]["T"])
        f = [original / "clips" / (x["key"] + ".mp4") for x in src]
        prefix = paired(f, src)[0]
        assert prefix >= src[1]["fork"]
        change = []
        for arm in sim.ARMS:
            subset = [r for r in case if r["arm"] == arm]
            paths = []
            for row, base in zip(subset, src, strict=True):
                assert row["name"] == name and row["paired"] == base["key"]
                assert all(
                    row[k] == base[k] for k in ("T", "start", "seed", "mode", "glove")
                )
                path = TARGET / "clips" / (row["key"] + ".mp4")
                assert sim.sha(path) == row["sha"]
                paths.append(path)
            diff = paired(paths, src)[0]
            assert diff >= prefix
            change.append(diff - prefix)
        results.append(change)
        print(seed, change, flush=True)
    verify = dict(
        hands=len(times),
        clips=len(rows),
        minT=min(times),
        maxT=max(times),
        preservedPrefixes=sum(len(v) for v in results),
        maxDelayFrames={a: max(r[i] for r in results) for i, a in enumerate(sim.ARMS)},
        gloveHands=sum(
            r["glove"] for r in rows if r["arm"] == "codec" and r["T"] is not None
        ),
        sha=sim.sha(sim.ROOT / "luzlenta.json"),
        originalSha=sim.sha(sim.ROOT / "optica.json"),
    )
    sim.save(HERE / "optica_lenta80.json", verify)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--worker", type=int, choices=(0, 1))
    p.add_argument("--audit", action="store_true")
    args = p.parse_args()
    (TARGET / "clips").mkdir(parents=True, exist_ok=True)
    if args.audit:
        check()
    else:
        for j, (name, seed) in enumerate(sim.SEEDS):
            if args.worker is None or j % 2 == args.worker:
                work(name, seed)
                print(name, seed, flush=True)
        merge()
