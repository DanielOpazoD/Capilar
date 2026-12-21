"""Auditoría del diseño y de archivos. No calcula resultados de ningún lector."""

import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
import peliculas82 as base

from sets168 import SETS, C

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def history():
    seeds, keys, hashes = set(), set(), set()
    for n in range(74, 84):
        home = C.parent / f"r{n}"
        for depth in ("*/clips", "*/*/clips"):
            for clips in home.glob(depth):
                for file in clips.parent.glob("[0-9]*.json"):
                    if not file.stem.isdecimal():
                        continue
                    seeds.add(int(file.stem))
                    data = read(file)
                    for r in data["rows"] if isinstance(data, dict) else data:
                        keys.add(r["key"])
                        hashes.add(r["sha"])
    # Incluir también los treinta y siete bancos de las catorce series previas, sin abrir evaluaciones.
    for cycle in (*range(84, 108), 109, 110, 111, 113, 119, 125, 131, 137, 143, 149, 155, 161, 167):
        home = (
            C.parent
            / (
                "ciclos84"
                if cycle < 90
                else "ciclos90"
                if cycle < 96
                else "ciclos96"
                if cycle < 102
                else "ciclos102"
                if cycle < 108
                else "ciclos108"
                if cycle < 114
                else "ciclos114"
                if cycle < 120
                else "ciclos120"
                if cycle < 126
                else "ciclos126"
                if cycle < 132
                else "ciclos132"
                if cycle < 138
                else "ciclos138"
                if cycle < 144
                else "ciclos144"
                if cycle < 150
                else "ciclos150"
                if cycle < 156
                else "ciclos156"
                if cycle < 162
                else "ciclos162"
            )
            / str(cycle)
        )
        old = read(home / "ready.json")
        for arm in ("prueba", "testigo"):
            manifest = home / f"{arm}.json"
            assert (
                sha256(manifest.read_bytes()).hexdigest()
                == old["sha256"][manifest.name]
            )
            for r in read(manifest):
                seeds.add(r["seed"])
                keys.add(r["key"])
                hashes.add(r["sha"])
    for bank in ("estres", "simetrico"):
        for r in read(C.parent / "ciclos90" / bank / "reto.json"):
            seeds.add(r["seed"])
            keys.add(r["key"])
            hashes.add(r["sha"])
    for r in read(C.parent / "ciclos96" / "estres" / "reto.json"):
        seeds.add(r["seed"])
        keys.add(r["key"])
        hashes.add(r["sha"])
    for seq, bank in (
        (s, b)
        for s in ("ciclos102", "ciclos108", "ciclos114", "ciclos120", "ciclos126", "ciclos132", "ciclos138", "ciclos144", "ciclos150", "ciclos156", "ciclos162")
        for b in ("estres", "deriva")
    ):
        for r in read(C.parent / seq / bank / "reto.json"):
            seeds.add(r["seed"])
            keys.add(r["key"])
            hashes.add(r["sha"])
    replica = C.parent / "ciclos144" / "replica" / "estres"
    assert sha256((replica / "reto.json").read_bytes()).hexdigest() == read(
        replica / "ready.json"
    )["sha256"]["reto.json"]
    for r in read(replica / "reto.json"):
        seeds.add(r["seed"])
        keys.add(r["key"])
        hashes.add(r["sha"])
    return seeds, keys, hashes


def design():
    plan = read(C / "sets.json")
    assert plan == {
        c: {a: list(s) for a, s in arms.items()} for c, arms in SETS.items()
    }
    seen = set()
    for cycle, arms in SETS.items():
        base.SETS = arms
        for a, seeds in arms.items():
            bands = Counter()
            level = Counter()
            for seed in seeds:
                assert seed not in seen
                seen.add(seed)
                cam, A, E, (x, y), start, width, strength = base.design(a, seed)
                assert 1.25 <= x < 4 <= y < 9.5
                assert 0 < start < start + width <= 10 and 0.11 <= strength <= 0.31
                assert (A, E) == (1.0, 1.0) if a == "testigo" else A in (2.0, 3.25, 4.5)
                bands[cam, 4 if y < 6 else 6 if y < 8 else 8] += 1
                level[cam, A] += 1
            assert len(bands) == 6 and set(bands.values()) == {len(seeds) // 6}
            assert len(level) == (6 if a == "prueba" else 2)
            assert set(level.values()) == {len(seeds) // len(level)}
    assert len(seen) == 96
    assert seen.isdisjoint(range(8300001, 8300097))
    assert seen.isdisjoint(range(8200001, 8200049))
    return seen


def examine(cycle, prior):
    base.SETS = SETS[cycle]
    root = C / cycle
    ready = read(root / "ready.json")
    for file, expected in ready["sha256"].items():
        assert sha256((root / file).read_bytes()).hexdigest() == expected
    keys = []
    output = {}
    for a, seeds in base.SETS.items():
        data = read(root / f"{a}.json")
        assert len(data) == len(seeds) * 10
        pairs = early = invisible = 0
        for k, seed in enumerate(seeds):
            batch = data[10 * k : 10 * k + 10]
            assert batch == read(root / a / f"{seed}.json")
            camera, A, E, (x, y), onset, width, power = base.design(a, seed)
            assert [r["T"] for r in batch] == [
                x,
                None,
                y,
                None,
                None,
                None,
                x,
                y,
                None,
                None,
            ]
            for j, r in enumerate(batch):
                assert (
                    r["seed"],
                    r["index82"],
                    r["camera81"],
                    r["tissue81"],
                    r["exposure81"],
                ) == (seed, j, camera, A, E)
                assert r["key"] not in prior[1] and r["sha"] not in prior[2]
                prior[1].add(r["key"])
                prior[2].add(r["sha"])
                keys.append(r["key"])
                assert (
                    sha256(
                        (root / a / "clips" / (r["key"] + ".mp4")).read_bytes()
                    ).hexdigest()
                    == r["sha"]
                )
                with np.load(
                    root / "raw" / (r["key"] + ".npz"), allow_pickle=False
                ) as f:
                    assert f["digest"].item() == r["sha"]
                if j in base.PARENT:
                    pairs += 1
                    assert r["paired82"] == batch[base.PARENT[j]]["key"]
                    if j >= 8:
                        assert (
                            r["artifactStart82"],
                            r["artifactDuration82"],
                            r["artifactStrength82"],
                        ) == (onset, width, power)
                    n = round(30 * r["start"])
                    expected = (
                        r["fork"]
                        if j in (1, 3)
                        else n + int((onset if j >= 8 else r["T"]) * 30) + 1
                    )
                    assert expected == r["protectedFrames82"]
                    early += int(r["firstDifference82"] < expected)
                    invisible += int(r["firstDifference82"] >= n + 301)
        assert pairs == 6 * len(seeds) and not early
        output[a] = dict(
            hands=len(seeds),
            videos=len(data),
            gloves=sum(r["glove"] for r in data[::10]),
            camera=Counter(r["camera81"] for r in data[::10]),
            tissue=Counter(r["tissue81"] for r in data[::10]),
            exposure=Counter(r["exposure81"] for r in data[::10]),
            pairs=pairs,
            early=early,
            invisible=invisible,
        )
    assert ready["videos"] == ready["raw"] == len(keys)
    with np.load(root / "referencia.npz", allow_pickle=False) as ref:
        assert ref["keys"].tolist() == keys
        assert ref["d"].shape == (len(keys), 38) and ref["d"].dtype == np.float32
        assert np.isfinite(ref["d"]).all()
    return dict(sha256=ready["sha256"], groups=output)


def main():
    if not __debug__:
        raise ValueError("No usar -O")
    seeds = design()
    prior = history()
    participants = seeds | set(range(8200001, 8200049)) | set(range(8300001, 8300097))
    assert len(participants) == 240 and participants.isdisjoint(prior[0])
    print(
        "Manos nuevas",
        len(participants),
        "anteriores",
        len(prior[0]),
        "SHA-256 previos",
        len(prior[2]),
        flush=True,
    )
    if "--diseño" in sys.argv:
        return
    out = dict(previousSeeds=len(prior[0]), previousHashes=len(prior[2]), cycles={})
    for cycle in SETS:
        out["cycles"][cycle] = examine(cycle, prior)
        print("Integridad", cycle, flush=True)
    assert len(prior[2]) == out["previousHashes"] + 960
    (HERE / "Integridad.json").write_text(
        json.dumps(out, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
