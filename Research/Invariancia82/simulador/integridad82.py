"""Auditar solo el banco y sus metadatos. Nunca abrir las respuestas del lector."""

import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import sleep

import cv2 as cv
import numpy as np
from banco51 import transport

from peliculas82 import PARENT, ROOT, SETS, design, series, sim

HERE = Path(__file__).resolve().parent


def record(path):
    return json.loads(path.read_text())


def pickup(path, k, xy):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS) - 30.0) < 1.0e-5
        cap.set(cv.CAP_PROP_POS_FRAMES, k)
        ok, img = cap.read()
        assert ok and abs(cap.get(cv.CAP_PROP_POS_FRAMES) - 1 - k) < 0.01
        y, x = np.indices(img.shape[:2])
        ok = (x - xy[0]) ** 2 + (y - xy[1]) ** 2 <= (3.0 * img.shape[1] / 90.0) ** 2
        assert ok.sum() > 0
        return img[ok].mean(axis=0)[::-1]
    finally:
        cap.release()


def check(group, seed):
    home = ROOT / group
    rows = record(home / f"{seed}.json")
    assert len(rows) == 10
    cam, A, E, times, onset, width, strength = design(group, seed)
    profiles = []
    files = []
    for j, ((r, h, stage, amp), d) in enumerate(
        zip(series(group, seed), rows, strict=True)
    ):
        assert (r["goal"], r["key"], r["mode"], r["law61"], stage, amp) == (
            d["T"],
            d["key"],
            d["mode"],
            d["law"],
            d["condition"],
            d["amplitude"],
        )
        assert d["index82"] == j and d["seed"] == seed
        assert (d["camera81"], d["tissue81"], d["exposure81"]) == (cam, A, E)
        assert d["paired82"] == (rows[PARENT[j]]["key"] if j in PARENT else None)
        if j >= 8:
            assert (
                d["artifactStart82"],
                d["artifactDuration82"],
                d["artifactStrength82"],
            ) == (onset, width, strength)
        t = np.arange(-round(r["start"] * 30), 301) / 30
        profiles.append(sim.fields(h, r, t))
        file = home / "clips" / (d["key"] + ".mp4")
        assert d["sha"] == sha256(file.read_bytes()).hexdigest()
        files.append(file)
        if j == 3:
            peak = round(30 * (onset + width / 2))
            frame = round(r["start"] * 30) + peak
            pos = sim.material(h, r)[0][0]
            center = transport(r, peak / 30.0) @ np.r_[pos, 1.0]
        if j in PARENT:
            prefix = d["protectedFrames82"]
            assert prefix <= d["firstDifference82"] <= len(t)
            assert prefix == (
                d["fork"]
                if j in (1, 3)
                else round(r["start"] * 30)
                + int((onset if j >= 8 else r["goal"]) * 30)
                + 1
            )
            a = profiles[PARENT[j]]
            b = profiles[j]
            for k in (1, 2):
                np.testing.assert_array_equal(a[k], b[k])
            for k in (0, 3):
                if j >= 8:
                    np.testing.assert_array_equal(a[k], b[k])
                else:
                    np.testing.assert_allclose(
                        a[k][:prefix], b[k][:prefix], atol=1.0e-9, rtol=0
                    )
                    assert np.max(abs(a[k] - b[k])) > 1.0e-8
    controls = [pickup(files[j], frame, center) for j in (3, 8, 9)]
    return rows, [(q - controls[0]).tolist() for q in controls[1:]]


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


def audit(wait):
    old, keys, hashes = prior()
    for group in (
        "ajuste",
        "prueba",
        "testigo",
        "escuelaA",
        "escuelaB",
        "inversion",
        "factorial",
    ):
        p = ROOT.parent / "r81"
        docs = (
            record(p / "factorial" / "banco.json")
            if group == "factorial"
            else record(p / f"{group}.json")
        )
        for rec in docs:
            old.add(rec["seed"])
            for r in rec.get("rows", [rec]):
                keys.add(r["key"])
                hashes.add(r["sha"])
    seeds = set().union(*SETS.values())
    assert len(seeds) == 210 and seeds.isdisjoint(old)
    out = dict(previousSeeds=len(old), previousHashes=len(hashes), groups={})
    for group, block in SETS.items():
        merged = []
        contrast = []
        for i, seed in enumerate(block, 1):
            while wait and not (ROOT / group / f"{seed}.json").exists():
                sleep(1)
            rows, diff = check(group, seed)
            for r in rows:
                assert r["sha"] not in hashes and r["key"] not in keys
                keys.add(r["key"])
                hashes.add(r["sha"])
            merged.extend(rows)
            contrast.append(diff)
            if i % 10 == 0:
                print(group, i, flush=True)
        file = ROOT / f"{group}.json"
        while wait and not file.exists():
            sleep(1.0)
        assert merged == record(file) and len(merged) == len(block) * 10
        hosts = merged[::10]
        rec = dict(
            hands=len(hosts),
            videos=len(merged),
            gloveHands=sum(r["glove"] for r in hosts),
            camera=Counter(r["camera81"] for r in hosts),
            augmented=sum(r["tissue81"] > 1 for r in hosts),
            duration=Counter(
                "4-6" if r["T"] < 6 else "6-8" if r["T"] < 8 else "8-9.5"
                for r in merged[2::10]
            ),
            manifest=sha256(file.read_bytes()).hexdigest(),
        )
        assert rec["augmented"] == {"ajuste": 45, "prueba": 60, "testigo": 0}[group]
        assert set(rec["camera"].values()) == {len(hosts) // 2} and set(
            rec["duration"].values()
        ) == {len(hosts) // 3}
        for k in PARENT:
            clips = merged[k::10]
            rec[k] = dict(
                n=len(clips),
                early=sum(
                    r["firstDifference82"] < r["protectedFrames82"] for r in clips
                ),
                invisible=sum(
                    r["firstDifference82"] >= round(r["start"] * 30) + 301
                    for r in clips
                ),
            )
            if k >= 8:
                q = np.array(contrast)[:, k - 8]
                rec[k].update(
                    medianRGB=np.median(q, 0).tolist(),
                    direction=int((q[:, 1] * (1 if k == 8 else -1) > 0).sum()),
                )
        out["groups"][group] = rec
        (ROOT / f"{group}_rgb.json").write_text(json.dumps(contrast, allow_nan=False))
    (HERE / "Integridad.json").write_text(
        json.dumps(out, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("No usar -O")
    audit("--esperar" in sys.argv)
