"""Recalcular los agregados a partir de Escenas.json sin dependencias externas."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path


def validate(scenes):
    assert [s["seed"] for s in scenes] == list(range(11200001, 11200065))
    assert sorted(int((s["T"] - 1) * 64 / 7) for s in scenes) == list(range(64))
    cells = Counter()
    digests = {}
    keys = set()
    stats = [
        {
            "slot": j,
            "identical": 0,
            "sameAtCross": 0,
            "sameHalfSecondLater": 0,
            "maxResidualError": 0.0,
        }
        for j in (1, 2, 3)
    ]
    for s in scenes:
        assert s["camera"] in ("examen", "replica") and s["tissue"] in (1, 3.25)
        assert s["arm"] in ("limpio", "luz", "movimiento", "ambos")
        cells[s["camera"], s["tissue"], s["arm"], int((s["T"] - 1) * 4 / 7)] += 1
        assert abs(s["at"] - 0.1) < 1e-8
        assert -1e-7 <= (s["cross"] - s["k0"]) / 30 - s["T"] <= 1 / 30 + 1e-6
        clips = s["clips"]
        assert (
            len(clips) == 4 and clips[0]["fork"] is None and clips[0]["terminal"] <= 0.1
        )
        for clip in clips:
            d = clip["sha"]
            assert len(d) == 64 and digests.setdefault(d, s["seed"]) == s["seed"]
            assert len(clip["key"]) == 24 and clip["key"] not in keys
            keys.add(clip["key"])
        assert len(s["first"]) == 6
        for a, b in combinations(range(4), 2):
            f = s["first"][f"{a}{b}"]
            earliest = min(
                c["fork"] for c in (clips[a], clips[b]) if c["fork"] is not None
            )
            assert f is None or earliest <= f <= s["k0"] + 300
        for j, lim in enumerate((0.15, 0.115, 0.102), 1):
            assert s["k0"] < clips[j]["fork"] <= s["cross"]
            diff = abs(clips[j]["terminal"] - lim)
            assert diff < 1e-8
            v = stats[j - 1]
            v["maxResidualError"] = max(v["maxResidualError"], diff)
            f = s["first"][f"0{j}"]
            v["identical"] += int(f is None)
            v["sameAtCross"] += int(f is None or f > s["cross"])
            v["sameHalfSecondLater"] += int(f is None or f > s["cross"] + 15)
    assert len(cells) == 64 and all(v == 1 for v in cells.values())
    # En un vídeo que termina en el instante t solo hay cuadros con fecha <= t.
    bounds = []
    for wait in (0.0, 0.125, 0.25, 0.5, 1.0, 2.0):
        indistinguishable = [0, 0, 0]
        overlap = 0
        for s in scenes:
            horizon = s["k0"] + int((s["T"] + wait) * 30)
            assert horizon <= s["k0"] + 300
            first = [s["first"][k] for k in ("01", "02", "03")]
            same = [f is None or f > horizon for f in first]
            overlap += int(any(same))
            for j, value in enumerate(same):
                indistinguishable[j] += int(value)
        bounds.append(
            {
                "secondsAfterT": wait,
                "samePrefixByControl": indistinguishable,
                "samePrefixAny": overlap,
                "maxDetectableNoFP": len(scenes) - overlap,
            }
        )
    return {
        "prefixes": bounds,
        "hands": len(scenes),
        "videos": len(keys),
        "uniqueSHA": len(digests),
        "arms": 4,
        "perCell": 4,
        "laws": dict(Counter(s["law"] for s in scenes)),
        "firstBeforeFork": 0,
        "minT": min(s["T"] for s in scenes),
        "maxT": max(s["T"] for s in scenes),
        "maxDelay": max((s["cross"] - s["k0"]) / 30 - s["T"] for s in scenes),
        "maxDeficitErrorAtT": max(abs(s["at"] - 0.1) for s in scenes),
        "byControl": stats,
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    here = Path(__file__).resolve().parent
    result = validate(json.loads((here / "Escenas.json").read_text()))
    published = json.loads((here / "Integridad.json").read_text())
    assert sum(published.pop("registro").values()) == result["videos"]
    assert published == result
    print(json.dumps(result, indent=2))
