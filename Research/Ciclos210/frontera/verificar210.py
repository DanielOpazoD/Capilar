"""Auditar tiempos, emparejamiento e igualdad de prefijos con Python estándar."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path

GROUPS = ("frontera", "fina", "fuerte")
HORIZONS = (0.0, 0.125, 0.25, 0.5, 1.0, 2.0)


def overlap(scene, name, wait):
    # Solo se consideran imágenes con fecha de presentación dentro del plazo.
    end = scene["k0"] + int((scene["T"] + wait) * 30)
    assert end <= scene["k0"] + 300
    return [
        t is None or t > end
        for t in (scene["copies"][name]["first"][k] for k in ("01", "02", "03"))
    ]


def verify(scenes):
    assert [s["seed"] for s in scenes] == list(range(11600001, 11600065))
    assert sorted(int((s["T"] - 1) * 64 / 7) for s in scenes) == list(range(64))
    assert (
        len(
            {
                (s["camera"], s["tissue"], s["arm"], int((s["T"] - 1) * 4 / 7))
                for s in scenes
            }
        )
        == 64
    )
    keys = set()
    files = {}
    rgb = {}
    for s in scenes:
        assert s["camera"] in ("examen", "replica") and s["tissue"] in (1, 3.25)
        assert s["arm"] in ("limpio", "luz", "movimiento", "ambos")
        assert -1e-7 <= (s["cross"] - s["k0"]) / 30 - s["T"] <= 1 / 30 + 1e-6
        assert abs(s["at"] - 0.1) < 1e-8
        clips = s["clips"]
        assert (
            len(clips) == 4 and clips[0]["fork"] is None and clips[0]["terminal"] <= 0.1
        )
        for j, clip in enumerate(clips):
            assert len(clip["key"]) == 24 and clip["key"] not in keys
            keys.add(clip["key"])
            assert len(bytes.fromhex(clip["rgb"])) == 32
            assert rgb.setdefault(clip["rgb"], s["seed"]) == s["seed"]
            if j:
                assert s["k0"] < clip["fork"] <= s["cross"]
                assert abs(clip["terminal"] - (0, 0.15, 0.115, 0.102)[j]) < 1e-8
        copies = s["copies"]
        assert (
            set(copies) == set(GROUPS)
            and copies["fina"]["crf"] == 17
            and copies["fuerte"]["crf"] == 35
        )
        if copies["frontera"]["crf"] == 17:
            assert copies["frontera"] == copies["fina"]
        for v in copies.values():
            assert len(v["sha"]) == 4 and len(v["first"]) == 6
            for d in v["sha"]:
                assert (
                    len(bytes.fromhex(d)) == 32
                    and files.setdefault(d, s["seed"]) == s["seed"]
                )
            for a, b in combinations(range(4), 2):
                f = v["first"][f"{a}{b}"]
                start = min(
                    c["fork"] for c in (clips[a], clips[b]) if c["fork"] is not None
                )
                assert f is None or start <= f <= s["k0"] + 300
                if v["sha"][a] == v["sha"][b]:
                    assert f is None
    summary = {
        "hands": len(scenes),
        "uniqueRgb": len(rgb),
        "files": len(keys) * 3,
        "uniqueFiles": len(files),
        "firstBeforeFork": 0,
        "maxDelay": max((s["cross"] - s["k0"]) / 30 - s["T"] for s in scenes),
        "maxDeficitErrorAtT": max(abs(s["at"] - 0.1) for s in scenes),
        "nativeCRF": dict(
            sorted(Counter(str(s["copies"]["frontera"]["crf"]) for s in scenes).items())
        ),
    }
    for name in GROUPS:
        prefixes = []
        for wait in HORIZONS:
            same = [overlap(s, name, wait) for s in scenes]
            prefixes.append(
                {
                    "secondsAfterT": wait,
                    "samePrefixByControl": [sum(c[i] for c in same) for i in range(3)],
                    "samePrefixAny": sum(map(any, same)),
                }
            )
        full = [s["copies"][name]["first"] for s in scenes]
        summary[name] = {
            "prefixes": prefixes,
            "uniqueSHA": len({x for s in scenes for x in s["copies"][name]["sha"]}),
            "identicalToEndByControl": [
                sum(f[f"0{j}"] is None for f in full) for j in (1, 2, 3)
            ],
            "identicalToEndAny": sum(
                any(f[f"0{j}"] is None for j in (1, 2, 3)) for f in full
            ),
        }
    pairs = []
    for wait in HORIZONS:
        equal = Counter(
            (any(overlap(s, "fina", wait)), any(overlap(s, "fuerte", wait)))
            for s in scenes
        )
        pairs.append(
            {
                "secondsAfterT": wait,
                "onlyFineIdentical": equal[True, False],
                "onlyStrongIdentical": equal[False, True],
                "bothIdentical": equal[True, True],
                "bothDifferent": equal[False, False],
            }
        )
    summary["paired"] = pairs
    return summary


def registrations(root, scenes):
    identical = {}
    common = set(range(len(scenes)))
    stats = {}
    for g in GROUPS:
        states = json.loads((root / f"Registro-{g}.json").read_text())
        assert len(states) == 256 and set(states) <= {
            "ok",
            "geometría",
            "sin seguimiento",
        }
        complete = set()
        blocked = set()
        for i, s in enumerate(scenes):
            reasons = states[4 * i : 4 * i + 4]
            if all(x == "ok" for x in reasons):
                complete.add(i)
                if any(s["copies"][g]["first"][k] is None for k in ("01", "02", "03")):
                    blocked.add(i)
            for digest, reason in zip(s["copies"][g]["sha"], reasons):
                assert identical.setdefault(digest, reason) == reason
        common.intersection_update(complete)
        stats[g] = {
            "reasons": dict(Counter(states)),
            "complete": len(complete),
            "identicalToEndAmongComplete": len(blocked),
            "potentiallyDistinctComplete": len(complete - blocked),
            "registeredBySlot": [states[j::4].count("ok") for j in range(4)],
        }
    stats["completeAllThree"] = len(common)
    return stats


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    folder = Path(__file__).resolve().parent
    data = json.loads((folder / "Escenas.json").read_text())
    proof = verify(data)
    assert proof == json.loads((folder / "Integridad.json").read_text())
    print(proof["paired"])
    print(registrations(folder, data))
