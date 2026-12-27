"""Validación de manifiestos y pares de películas. No usa resultados de lectores."""

import json
import sys
import time
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
from optica_auditoria80 import paired
from realismo78 import geometry, metrics

from banco81 import ROOT, SETS, factors

HERE = Path(__file__).resolve().parent


def audit(group, seed):
    home = ROOT / group
    rows = json.loads((home / f"{seed}.json").read_text())
    assert [r["T"] is not None for r in rows] == [
        True,
        False,
        True,
        False,
        False,
        False,
    ]
    cam, tissue, exposure = factors(group, seed)
    assert 1.25 <= rows[0]["T"] <= 6 <= rows[2]["T"] <= 9.5
    clips = []
    for r in rows:
        assert r["seed"] == seed
        assert (r["camera81"], r["tissue81"], r["exposure81"]) == (
            cam,
            tissue,
            exposure,
        )
        path = home / "clips" / (r["key"] + ".mp4")
        assert sha256(path.read_bytes()).hexdigest() == r["sha"]
        clips.append(path)
    g = geometry(cam, rows[0])
    checks = []
    for j in (0, 2):
        a, b = rows[j : j + 2]
        for key in (
            "start",
            "pressure",
            "law",
            "glove",
            "release",
            "xy",
            "camera81",
            "tissue81",
            "exposure81",
            "condition",
            "amplitude",
            "atten",
            "pulse",
            "crf",
            "rate",
            "auto",
        ):
            assert a[key] == b[key], (seed, key)
        first, frames = paired(clips[j : j + 2], rows[j : j + 2])
        assert first >= b["fork"], (seed, first, b["fork"])
        result = metrics(frames, g) if g is not None else None
        checks.append(dict(first=first, fork=b["fork"], metrics=result))
    return rows, checks


def prior():
    seeds, keys, hashes = set(), set(), set()
    for number in range(74, 81):
        for folder in (ROOT.parent / f"r{number}").glob("**/clips"):
            if folder.parent.name not in (
                "examen",
                "replica",
                "entrena",
                "verifica",
                "confirmA",
                "confirmB",
                "optica",
                "luzlenta",
            ):
                continue
            for file in folder.parent.glob("[0-9]*.json"):
                if not file.stem.isdecimal():
                    continue
                data = json.loads(file.read_text())
                for r in data["rows"] if isinstance(data, dict) else data:
                    seeds.add(r["seed"])
                    keys.add(r["key"])
                    hashes.add(r["sha"])
    return seeds, keys, hashes


def process(wait):
    if not __debug__:
        raise ValueError("No usar -O")
    old, keys, hashes = prior()
    info = dict(priorSeeds=len(old), priorHashes=len(hashes), groups={})
    seeds = set().union(*SETS.values())
    assert len(seeds) == 180 and not seeds & old
    for group, assigned in SETS.items():
        dest = ROOT / group
        rows = []
        measurements = []
        for j, seed in enumerate(assigned):
            while wait and not (dest / f"{seed}.json").exists():
                time.sleep(1.0)
            batch, stats = audit(group, seed)
            for r in batch:
                assert r["key"] not in keys and r["sha"] not in hashes
                keys.add(r["key"])
                hashes.add(r["sha"])
            rows.extend(batch)
            measurements.extend(stats)
            if (j + 1) % 10 == 0:
                print(group, j + 1, flush=True)
        f = ROOT / f"{group}.json"
        while wait and not f.exists():
            time.sleep(1.0)
        assert rows == json.loads(f.read_text())
        counts = Counter(
            (r["camera81"], r["tissue81"], r["exposure81"]) for r in rows[::6]
        )
        assert (len(counts), set(counts.values())) == (
            (2, {30}) if group == "testigo" else (30, {2})
        )
        data = dict(
            hands=len(assigned),
            films=len(rows),
            gloveHands=sum(r["glove"] for r in rows[::6]),
            pairs=len(measurements),
            preForkDifferences=sum(z["first"] < z["fork"] for z in measurements),
            indistinguishable=sum(
                z["first"] == round(r["start"] * 30) + 301
                for z, r in zip(
                    measurements, [r for r in rows if r["T"] is not None], strict=True
                )
            ),
            manifest=sha256(f.read_bytes()).hexdigest(),
        )
        for idx, k in enumerate(("fast", "slow")):
            sample = [d["metrics"] for d in measurements[idx::2] if d["metrics"]]
            data[k] = dict(
                usable=len(sample),
                **{
                    m: float(np.median([z[m] for z in sample]))
                    for m in (
                        "d18_delta_green",
                        "d18_green",
                        "d18_red",
                        "d18_near_ceiling_r",
                        "tracking_disagreement_d",
                    )
                },
            )
        info["groups"][group] = data
        (ROOT / f"{group}_integridad.json").write_text(
            json.dumps(measurements, allow_nan=False)
        )
    (HERE / "Integridad.json").write_text(
        json.dumps(info, allow_nan=False, indent=1) + "\n"
    )


if __name__ == "__main__":
    process("--esperar" in sys.argv)
