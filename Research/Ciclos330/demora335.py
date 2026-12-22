"""Auditar el banco nativo con los metadatos del simulador. No se usan decisiones de lectores."""

import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import UTC, datetime
from math import ceil
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build/ciclos330"
BANK = HOME / "frontera"
MATRIX = HOME / "lectura/frontera/entradas/Aestres.npz"
TABLE = HERE / "Demora335.csv"
REPORT = HERE / "Frontera335.json"
SEEDS = range(27700001, 27700097)
ARMS = ("limpio", "luz", "movimiento", "ambos")
FPS = 30


def load(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_tracks(data, tracking):
    import numpy as np

    records = HOME / "seguimiento" / tracking["token"]
    reasons = Counter()
    for r in data:
        for key in ("shaEvent", "shaControl"):
            record = records / (r[key] + ".npz")
            if not record.exists():
                continue
            with np.load(record, allow_pickle=False) as f:
                reason = str(f["reason"].item())
                reasons[reason] += 1
                if reason != "ok":
                    assert f.files == ["reason"]
                    continue
                assert f["views"].shape == (4, 38, 92)
                xy = f["xy"]
                assert xy.shape == (39, 13, 2)
                assert np.isfinite(f["views"]).all() and np.isfinite(xy).all()
                assert (xy >= 2).all() and (xy < [142, 254]).all()
    assert sum(reasons.values()) == tracking["trajectories"]
    return dict(reasons)


def rows():
    import numpy as np

    manifest = BANK / "reto.json"
    assert sha(manifest) == load(BANK / "ready.json")["sha256"]["reto.json"]
    source = load(manifest)
    assert len(source) == len({r["key"] for r in source}) == 768
    # La tabla de índices solo vincula la clave de cada archivo a su perfil.
    keys = {r["key"]: r["index"] for r in load(MATRIX.with_suffix(".json"))}
    assert (
        set(keys)
        == {r["key"] for r in source}
        == {p.stem for p in (BANK / "reto/clips").glob("*.mp4")}
    )
    with np.load(MATRIX, allow_pickle=False) as f:
        x = f["profile"]
        geom = f["geom"]
    assert x.shape == (len(geom), 38, 92) and np.isfinite(x).all()
    assert sorted(i for i in keys.values() if i is not None) == list(range(len(x)))
    timing = load(BANK / "generacion335.json")
    for i, seed in enumerate(SEEDS):
        group = source[8 * i : 8 * i + 8]
        meta = load(BANK / "audit" / f"{seed}.json")
        assert meta["seed"] == seed and all(
            r["seed"] == seed and r["fps"] == FPS for r in group
        )
        for r in group:
            clip = (BANK / "reto/clips" / (r["key"] + ".mp4")).read_bytes()
            assert hashlib.sha256(clip).hexdigest() == r["sha"]
            assert b"avc1" in clip[:32] and b"x264" in clip[:1024]
        onset = round(group[0]["start"] * FPS)
        end = onset + 10 * FPS + 1
        assert meta["indistinguishable"] == sum(
            z == end for z in meta["firstDifference"]["perfusion"]
        )
        for j, (ev, ctrl) in enumerate(zip(group[::2], group[1::2], strict=True)):
            assert ev["paired82"] == ctrl["key"] and ctrl["paired82"] == ev["key"]
            assert ev["arm90"] == ctrl["arm90"] == ARMS[j]
            assert 7.5 <= ev["T"] < 8.5 and ctrl["T"] is None
            assert ev["start"] == ctrl["start"] and round(ev["start"] * FPS) == onset
            first = meta["firstDifference"]["perfusion"][j]
            fork = meta["protectedFrames"]["perfusion"]
            assert onset < fork == ctrl["fork"] <= first <= end
            a, b = keys[ev["key"]], keys[ctrl["key"]]
            moment = ev["schedule90"]["cameraStart"]
            # Los cuatro contrastes de movimiento se agrupan por condición lumínica y desenlace.
            cam = meta["firstDifference"]["camera"][j]
            yield {
                "seed": seed,
                "arm": ARMS[j],
                "event": ev["key"],
                "control": ctrl["key"],
                "shaEvent": ev["sha"],
                "shaControl": ctrl["sha"],
                "T": ev["T"],
                "stop": 1 - ctrl["ceiling"],
                "camera": ev["camera81"],
                "contrast": ev["tissue81"],
                "crf": ev["crf"],
                "glove": int(ev["glove"]),
                "fingers": ev["fingers"],
                "moment": moment,
                "startFrame": onset,
                "cameraComparison": (
                    "limpio-movimiento cruce",
                    "limpio-movimiento parada",
                    "luz-ambos cruce",
                    "luz-ambos parada",
                )[j],
                "cameraLag": cam - onset - round(FPS * moment) - 1,
                "forkFrame": fork - onset,
                "lagFromFork": first - fork if first < end else None,
                "firstFrame": first - onset if first < end else None,
                "delayFrames": first - onset - ceil(FPS * ev["T"])
                if first < end
                else None,
                "registered": sum(k is not None for k in (a, b)),
                "eligible": sum(int(geom[k]) for k in (a, b) if k is not None),
                "sameProfile": int(np.array_equal(x[a], x[b]))
                if a is not None and b is not None
                else None,
                "elapsedToHand": timing["secondsToHand"][str(seed)],
            }


def export():
    data = list(rows())
    with TABLE.open("w", newline="") as f:
        w = csv.DictWriter(f, data[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    timing = load(BANK / "generacion335.json")
    tracking = load(BANK / "trayectorias335.json")
    start = timing["startUTC"]
    return {
        "startedUTC": datetime.fromtimestamp(start, UTC).isoformat(),
        "workers": timing["workers"],
        "generationSeconds": timing["elapsed"],
        "matrixSecondsSinceStart": MATRIX.stat().st_mtime - start,
        "trackingSeconds": tracking["seconds"],
        "totalSeconds": tracking["clockStart"] + tracking["seconds"] - start,
        "tracksChecked": tracking["trajectories"],
        "trackStatus": verify_tracks(data, tracking),
        "codec": "H.264 (x264)",
        "manifestSHA256": sha(BANK / "reto.json"),
        "matrixSHA256": sha(MATRIX),
        "tableSHA256": sha(TABLE),
    }


def stats(data):
    valid = [r for r in data if r["firstFrame"]]
    diff = [int(r["delayFrames"]) for r in valid]
    lag = [int(r["lagFromFork"]) for r in valid]
    return {
        "pairs": len(data),
        "identicalDecoded": len(data) - len(valid),
        "identicalFiles": sum(r["shaEvent"] == r["shaControl"] for r in data),
        "noDifferenceBy9.9": sum(
            not r["firstFrame"] or int(r["firstFrame"]) > 297 for r in data
        ),
        "late": sum(d > 0 for d in diff),
        "afterHalf": sum(d > 15 for d in diff),
        "maxDelayFrames": max(diff, default=None),
        "medianDelayFrames": median(diff) if diff else None,
        "medianLagFromFork": median(lag) if lag else None,
        "maxLagFromFork": max(lag, default=None),
        "comparableProfiles": sum(bool(r["sameProfile"]) for r in data),
        "identicalProfiles": sum(r["sameProfile"] == "1" for r in data),
    }


def audit():
    with TABLE.open() as f:
        data = list(csv.DictReader(f))
    assert (
        len(data) == 384
        and len({r[k] for r in data for k in ("event", "control")}) == 768
    )
    assert {int(r["seed"]) for r in data} == set(SEEDS)
    cells = Counter()
    for i, r in enumerate(data):
        assert r["arm"] == ARMS[i % 4] and int(r["seed"]) == SEEDS[i // 4]
        assert 7.5 <= float(r["T"]) < 8.5
        assert int(r["cameraLag"]) >= 0
        assert 0 <= int(r["eligible"]) <= int(r["registered"]) <= 2
        if r["firstFrame"]:
            assert (
                int(r["lagFromFork"]) == int(r["firstFrame"]) - int(r["forkFrame"]) >= 0
            )
            assert int(r["delayFrames"]) == int(r["firstFrame"]) - ceil(
                FPS * float(r["T"])
            )
        else:
            assert not r["delayFrames"] and not r["lagFromFork"]
        if i % 4 == 0:
            cells[
                r["camera"],
                float(r["contrast"]) > 1,
                int((float(r["T"]) - 7.5) * 4),
                r["moment"],
            ] += 1
    assert len(cells) == 48 and set(cells.values()) == {2}
    assert sum(float(r["T"]) >= 8 for r in data) == 192
    return {
        **stats(data),
        "hands": len(SEEDS),
        "fps": FPS,
        "videos": 2 * len(data),
        "uniqueFiles": len({r[k] for r in data for k in ("shaEvent", "shaControl")}),
        "glovedHands": sum(int(r["glove"]) for r in data[::4]),
        "registered": sum(int(r["registered"]) for r in data),
        "eligible": sum(int(r["eligible"]) for r in data),
        "cameraLag": dict(Counter(r["cameraLag"] for r in data)),
        "byArm": {arm: stats([r for r in data if r["arm"] == arm]) for arm in ARMS},
        "byCRF": {
            q: stats([r for r in data if r["crf"] == q])
            for q in sorted({r["crf"] for r in data})
        },
        "byTarget": {
            f"[{lo:.2f}, {lo + 0.25:.2f})": stats(
                [r for r in data if lo <= float(r["T"]) < lo + 0.25]
            )
            for lo in (7.50, 7.75, 8.00, 8.25)
        },
        "byContrast": {
            q: stats([r for r in data if r["contrast"] == q])
            for q in sorted({r["contrast"] for r in data})
        },
        "delayedSeeds": [
            {"seed": r["seed"], "arm": r["arm"], "frames": int(r["delayFrames"])}
            for r in data
            if r["delayFrames"] and int(r["delayFrames"]) > 15
        ],
    }


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    if "--exportar" in sys.argv:
        result = {"generation": export(), "audit": audit()}
        REPORT.write_text(
            json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        )
    result = load(REPORT)
    assert sha(TABLE) == result["generation"]["tableSHA256"]
    assert result["audit"] == audit()
    print(
        result["generation"],
        {k: v for k, v in result["audit"].items() if k not in ("byArm", "byCRF")},
    )
