"""Separar cambios en la selección, el tiempo y la localización a partir de los CSV."""

import json
from collections import Counter, defaultdict

import numpy as np

from informe317 import (
    COPIES,
    FRESH,
    ROOT,
    VERSIONS,
    compare,
    datasets,
    pack,
    read,
    report,
)


def difference(rows):
    shared = [r for r in rows if r["244"] and r["316"]]
    corrected = [r for r in rows if r["via"] == "corrección"]
    added = [r for r in rows if r["316"] and not r["244"]]
    removed = [r for r in rows if r["244"] and not r["316"]]
    assert all(r["244"] and r["316"] for r in corrected)
    valid = [r for r in corrected if np.isfinite(compare(r, "316")[0])]

    def within(r, k):
        return compare(r, k)[0] < 0.5

    return {
        "tracks": dict(Counter(r["track"] for r in rows)),
        "shared": {k: report(shared, k) for k in ("244", "316")},
        "corrected": {k: report(corrected, k) for k in ("244", "316")},
        "gained": sum(within(r, "316") and not within(r, "244") for r in valid),
        "lost": sum(within(r, "244") and not within(r, "316") for r in valid),
        "added": report(added, "316"),
        "removed": report(removed, "244"),
        "below8": {
            k: sum((r["T"] or 0) >= 8 and bool(r[k]) and r[k]["t90"] < 8 for r in rows)
            for k in VERSIONS
        },
    }


def changes(rows):
    failures = []
    for r in rows:
        fp = [k for k in VERSIONS if compare(r, k)[1]]
        large = [k for k in VERSIONS if compare(r, k)[0] >= 1]
        if not fp and not ("316" in large and "244" not in large):
            continue
        failures.append(
            {
                k: r[k]
                for k in [
                    "serie",
                    "key",
                    "seed",
                    "arm",
                    "T",
                    "moment",
                    "ceiling",
                    "track",
                    "via",
                    "prior",
                    "minP",
                    "bound",
                    "spanT",
                    "apart",
                    "post",
                    "loop",
                    "confidence",
                    "drift",
                ]
            }
            | {
                "fp": fp,
                "large": large,
                "times": {k: r[k]["t90"] if r[k] else None for k in VERSIONS},
            }
        )
    return failures


def neural(rows):
    selected = [r for r in rows if r["track"] == "ok"]
    positives = [r for r in selected if r["T"] is not None]
    negatives = [r for r in selected if r["T"] is None]
    result = {
        "n": len(selected),
        "positive": len(positives),
        "controls": len(negatives),
    }
    for i in range(4):
        t, p = "t" + str(i), "p" + str(i)
        err = np.asarray([abs(r[t] - r["T"]) for r in positives])
        result[str(i)] = {
            "mae": float(err.mean()),
            "hit": int((err < 0.5).sum()),
            "large": int((err >= 1).sum()),
            "highNeg": sum(r[p] > 0.95 for r in negatives),
        }
    for k in ["originalT", "newT", "clock"]:
        err = np.asarray([abs(r[k] - r["T"]) for r in positives])
        result[k] = {
            "mae": float(err.mean()),
            "hit": int((err < 0.5).sum()),
            "large": int((err >= 1).sum()),
        }
    return result


def shifts(rows):
    out = {}
    lookup = {(r["seed"], r["arm"]): r for r in rows if r["T"] is not None}
    pairs = []
    for (seed, arm), r in lookup.items():
        if arm in ("limpio", "luz"):
            m = lookup[seed, "movimiento" if arm == "limpio" else "ambos"]
            assert m["T"] == r["T"] and m["moment"] == r["moment"]
            pairs.append((r, m))
    assert len(pairs) == 384
    for start in (None, 0.1, 0.5, 1.1):
        items = [(a, b) for a, b in pairs if start is None or a["moment"] == start]
        report_by_version = {}
        for k in VERSIONS:
            valid = [abs(a[k]["t90"] - b[k]["t90"]) for a, b in items if a[k] and b[k]]
            report_by_version[k] = {
                "total": len(items),
                "both": len(valid),
                "median": float(np.median(valid)) if valid else None,
                "p90": float(np.quantile(valid, 0.9)) if valid else None,
                "overHalf": sum(x >= 0.5 for x in valid),
                "quietOnly": sum(bool(a[k]) and not b[k] for a, b in items),
                "mobileOnly": sum(not a[k] and bool(b[k]) for a, b in items),
            }
        out[str(start)] = report_by_version
    return out


def gates(rows):
    # Solo propuestas nuevas, sin sumar aprobaciones heredadas de 244.
    rejected = [r for r in rows if not r["244"]]
    stages = {"eligible": rejected}
    stage = [r for r in rejected if r["track"] not in {"fuera", "ausente"}]
    stages["requested"] = stage
    stage = [r for r in stage if r["track"] == "ok"]
    stages["tracked"] = stage
    for label in ["valid", "stable", "clear"]:
        stage = [r for r in stage if r[label] == "True"]
        stages[label] = stage
    stages["emitted"] = [r for r in stage if r["316"]]
    assert len(stages["emitted"]) == sum(bool(r["316"]) for r in rejected)
    return {
        label: {
            "events": sum(r["T"] is not None for r in step),
            "controls": sum(r["T"] is None for r in step),
            "controlHands": len({r["seed"] for r in step if r["T"] is None}),
        }
        for label, step in stages.items()
    }


def timing(rows):
    valid = [r for r in rows if np.isfinite(compare(r, "316")[0])]
    if not valid:
        return {"n": 0}
    start = np.array([r["316"]["onset"] - r["start"] for r in valid])
    duration = np.array([r["316"]["t90"] - r["T"] for r in valid])
    end = start + duration
    return {
        "n": len(valid),
        "onsetMAE": float(abs(start).mean()),
        "onsetMax": float(abs(start).max()),
        "endMAE": float(abs(end).mean()),
        "durationBias": float(duration.mean()),
        "endBias": float(end.mean()),
        "early": int((duration <= -0.5).sum()),
        "late": int((duration >= 0.5).sum()),
    }


def duplicates(rows):
    index = {r["key"]: r for r in rows}
    out = []
    for pair in read(ROOT / "Identidad317.json")["proofs"]:
        event, control = (index[pair[k]] for k in ("event", "control"))
        assert event["T"] == float(pair["T"]) and control["T"] is None
        assert all(event[k] == control[k] for k in (*VERSIONS, "via", "track"))
        out.append({k: event[k] for k in (*VERSIONS, "via", "track", "seed")})
    return out


def audit():
    by, archive = datasets()
    fresh = [r for k in FRESH for r in by[k]]
    primary = by["examen"] + by["confirmacion"]
    copies = [r for k in COPIES for r in by[k]]
    assert len({(r["serie"], r["key"], r["arm"]) for r in copies}) == len(copies)
    strata = defaultdict(list)
    for r in primary:
        if r["T"] is not None:
            strata[(int((r["T"] - 6) * 2), r["moment"])].append(r)
    assert len(strata) == 12 and all(len(x) == 64 for x in strata.values())
    parity = read(ROOT / "Paridad317.json")
    required = {
        r["key"]
        for r in fresh
        if bool(r["316"]) != bool(r["244"]) or compare(r, "316")[1]
    }
    keys = {r["key"] for r in parity}
    assert len(keys) == len(parity) and required <= keys <= {r["key"] for r in fresh}
    assert max(r["error"] for r in parity) < 0.001
    groups = {
        "main": primary,
        "frontier": by["frontera"],
        "fresh": fresh,
        "archive": archive,
        "copies": copies,
        "motion": [r for r in primary if r["arm"] in ("movimiento", "ambos")],
    }
    data = {
        "identical": duplicates(fresh),
        "gates": {
            k: gates(groups[k])
            for k in ["main", "motion", "frontier", "archive", "copies"]
        },
        "timing": {k: timing(groups[k]) for k in ["main", "motion", "frontier"]}
        | {
            str(lo): timing([r for r in primary if lo <= (r["T"] or 0) < lo + 0.5])
            for lo in [6.0, 6.5, 7.0, 7.5]
        },
        "deltas": {k: difference(v) for k, v in groups.items()},
        "failures": {k: changes(groups[k]) for k in ("fresh", "archive", "copies")},
        "shifts": shifts(primary),
        "neural": neural(primary),
        "fresh": pack(fresh),
        "copies": pack(copies),
        "prior311": pack([r for r in archive if r["serie"].endswith("311")]),
        "near": pack(
            [r for r in fresh if r["T"] is None and 0.1 < r["ceiling"] <= 0.12]
        ),
        "parity": {
            "n": len(keys),
            "required": len(required),
            "error": max(r["error"] for r in parity),
        },
    }
    (ROOT / "Auditoria317.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(data["parity"], data["shifts"]["None"], data["neural"])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    audit()
