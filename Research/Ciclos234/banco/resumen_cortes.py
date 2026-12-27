"""Auditar la invariancia al truncamiento. Sin leer el sello ni el lector candidato."""

from collections import Counter
from statistics import median

from prefijos import BANK, HERE, get, write

OUT = BANK.parent / "cortes"
DELAYS = (0.0, 0.25, 0.5, 1.0)
METHODS = ("acortado80", "progresivo219")


def tabulate(rows):
    visible = [p for p in rows if p["n"] and p["full"]]
    aligned = [p for p in visible if p["shift"] <= 1e-8]
    assert all((p in aligned) == ("equal" in p) for p in rows)
    return {
        "n": len(rows),
        "neither": sum(not p["n"] and not p["full"] for p in rows),
        "firstOnly": sum(bool(p["n"]) and not p["full"] for p in rows),
        "secondOnly": sum(not p["n"] and bool(p["full"]) for p in rows),
        "both": len(visible),
        "differentOnsets": len(visible) - len(aligned),
        "aligned": len(aligned),
        "equalCommon": sum(p["equal"] for p in aligned),
        "restChanged": sum(p["rest"] > 0 for p in aligned),
        "skinChanged": sum(p["skin"] > 0 for p in aligned),
        "maxAbsSkinDifference": max((p["skin"] for p in aligned), default=None),
        "medianCommonWindows": median(min(p["n"], p["full"]) for p in aligned)
        if aligned
        else None,
    }


def report(block):
    counts = Counter(x for item in block for x in item["original80"])
    assert sum(counts.values()) == 48
    out = {"original80": dict(counts)}
    for method in METHODS:
        tracks = [x for row in block for x in row[method]["revision"]]
        pairs = [row[method]["actual"] for row in block]
        assert len(pairs) == 24 and len(tracks) == 48
        aligned = [p["sustained"] for p in pairs if "sustained" in p]
        actual = tabulate(pairs)
        assert len(aligned) == actual["aligned"]
        out[method] = {
            "cutVersusFull": tabulate(tracks),
            "recoveryVersusStop": {
                **actual,
                "sustainedOverPointOne": sum(v > 0.1 for v in aligned),
                "sustainedOverOne": sum(v > 1 for v in aligned),
                "medianSustained": median(aligned) if aligned else None,
            },
        }
    return out


def main():
    assert __debug__
    cases = []
    strata = Counter()
    hands = Counter()
    for i in range(24):
        seed, arm = 14300001 + 4 * i, i % 4
        record = get(OUT / f"{seed}.json")
        assert (seed, arm) == (record["seed"], record["arm"])
        assert len(record["archive"]) == 2
        a, b = get(BANK / "reto" / f"{seed}.json")[2 * arm : 2 * arm + 2]
        assert a["paired82"] == b["key"] and b["T"] is None and 6 <= a["T"] < 8
        assert a["start"] == b["start"] and a["fps"] == b["fps"] == 30
        for delay, row in zip(DELAYS, record["observations"], strict=True):
            n = int((a["start"] + a["T"] + delay + 1e-8) * 30) + 1
            assert delay == row["delay"] and [n, n] == row["frames"]
        hands[a["arm90"]] += 1
        strata[(a["camera81"], a["tissue81"] > 1)] += 1
        cases.append(record)
    assert sorted(hands.values()) == sorted(strata.values()) == [6] * 4
    summary = {
        "hands": len(cases),
        "cuts": 2 * len(cases) * len(DELAYS),
        "byIntervention": dict(hands),
        "byCameraAndContrast": [[a, b, n] for (a, b), n in sorted(strata.items())],
        "cpuFullVersusArchive80": tabulate([t for p in cases for t in p["archive"]]),
        "observations": [
            {"delay": d, **report([p["observations"][j] for p in cases])}
            for j, d in enumerate(DELAYS)
        ],
    }
    write(OUT / "DetalleCortes.json", cases)
    write(HERE / "Cortes.json", summary)


if __name__ == "__main__":
    main()
