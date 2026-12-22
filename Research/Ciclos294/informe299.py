"""Recalcular resultados a partir del CSV con NumPy, sin modelos ni videos."""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent / "Ciclos282"))
from metricas287 import compare, matched, read, report, resample

FRESH = ("examen", "confirmacion", "frontera")
FIELDS = [
    "serie",
    "bank",
    "seed",
    "slot",
    "key",
    "T",
    "start",
    "contrast",
    "arm",
    "glove",
    "camera",
    "via",
]
DATES = ["244", "292", "298", "original"]
DIAG = [
    "proposal",
    "confidence",
    "date",
    "width",
    "tail",
    "probed",
    "sensitivity",
    "count",
    "fall",
    "visible",
    "strength",
    "noise",
]
CSV = ROOT / "Tomas299.csv"


def export():
    from evaluar299 import DEST, OLD

    fields = (
        FIELDS
        + [k + "_" + v for k in DATES for v in ("t90", "onset", "at", "lo", "hi")]
        + DIAG
    )
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        for serie in [*FRESH, "copias", *OLD]:
            for r in read(DEST / (serie + ".json")):
                vals = {k: r.get(k) for k in FIELDS + DIAG}
                vals["serie"] = serie
                for k in DATES:
                    vals.update(
                        {
                            k + "_" + v: t
                            for v, t in (r.get(k) or {}).items()
                            if k + "_" + v in fields
                        }
                    )
                w.writerow(vals)


def parse(r):
    out = {k: r[k] for k in FIELDS}
    for k in ("T", "start", "contrast", *DIAG):
        out[k] = float(r[k]) if r[k] else None
    for k in DATES:
        out[k] = {
            v: float(r[k + "_" + v])
            for v in ("t90", "onset", "at", "lo", "hi")
            if r[k + "_" + v]
        } or None
    return out


def intervals(rows):
    valid = [r for r in rows if np.isfinite(compare(r, "298")[0])]
    width = []
    hands = defaultdict(list)
    covered = 0
    for r in valid:
        ev = r["298"]
        ok = ev["lo"] <= r["T"] <= ev["hi"]
        width.append(ev["hi"] - ev["lo"])
        hands[r["seed"]].append(ok)
        covered += int(ok)
    return {
        "n": len(valid),
        "covered": covered,
        "medianWidth": float(np.median(width)) if width else None,
        "hands": len(hands),
        "coveredHands": sum(all(v) for v in hands.values()),
    }


def pack(rows, keys=("244", "298")):
    result = {k: report(rows, k) for k in keys}
    result["interval"] = intervals(rows)
    result["paired"] = matched(rows, "244", "298")
    result["via"] = dict(Counter(r["via"] for r in rows))
    for name, invalid in [
        ("FP", lambda r, k: compare(r, k)[1]),
        ("Large", lambda r, k: compare(r, k)[0] >= 1),
        (
            "Under8",
            lambda r, k: (
                r["T"] is not None and r["T"] >= 8 and r[k] and r[k]["t90"] < 8
            ),
        ),
    ]:
        result["new" + name] = [
            r["key"] for r in rows if invalid(r, "298") and not invalid(r, "244")
        ]
    result["lostFast"] = [
        r["key"]
        for r in rows
        if r["T"] is not None
        and r["T"] < 3
        and compare(r, "244")[0] < 0.5
        and not compare(r, "298")[0] < 0.5
    ]
    return result


def summary():
    with CSV.open() as f:
        allrows = [parse(r) for r in csv.DictReader(f)]
    by = defaultdict(list)
    for r in allrows:
        by[r["serie"]].append(r)
    assert len(by) == 55 and len(allrows) == 38304
    primary = by["examen"] + by["confirmacion"]
    history = [r for r in allrows if r["serie"] not in FRESH + ("copias",)]
    assert len(history) == 35520 and len(by["copias"]) == 480
    assert len({r["seed"] for k in FRESH for r in by[k]}) == 288
    assert not (
        {r["seed"] for k in FRESH for r in by[k]} & {r["seed"] for r in history}
    )
    for k in FRESH:
        a = by[k]
        assert len(a) == 768 and sum(r["T"] is not None for r in a) == 384
        assert len({r["key"] for r in a}) == 768 and len({r["seed"] for r in a}) == 96
    new = {
        k: pack(v, ("244", "292", "298"))
        for k, v in [
            *[(k, by[k]) for k in FRESH],
            ("ambos", primary),
            ("base", [r for r in primary if r["contrast"] == 1]),
            ("alto", [r for r in primary if r["contrast"] > 1]),
            ("desde8", [r for r in by["frontera"] if (r["T"] or 0) >= 8]),
            *[
                (arm, [r for r in primary if r["arm"] == arm])
                for arm in ("limpio", "luz", "movimiento", "ambos")
                if arm != "ambos"
            ],
            ("luzMovimiento", [r for r in primary if r["arm"] == "ambos"]),
        ]
    }
    copies = {}
    for mode in ("neutral", "local", "ramp", "placebo", "moving"):
        a = [r for r in by["copias"] if r["arm"] == mode]
        assert len(a) == 96 and len({r["seed"] for r in a}) == 12
        z = pack(a)
        common = [
            abs(r["298"]["t90"] - r["original"]["t90"])
            for r in a
            if r["298"] and r["original"] and r["T"] is not None
        ]
        z["change"] = {
            "common": len(common),
            "median": float(np.median(common)) if common else None,
            "maximum": max(common) if common else None,
        }
        copies[mode] = z
    archive = pack(history)
    fast = pack([r for r in history if r["T"] is not None and r["T"] < 3])
    criteria = {}
    for k in FRESH[:2]:
        z = new[k]
        a, b = z["244"], z["298"]
        ci = z["interval"]
        criteria[k] = {
            "coverage": b["valid"] > a["valid"],
            "hit": b["hit"] > a["hit"],
            "precision": b["precision"] >= a["precision"],
            "mae": b["mae"] <= a["mae"],
            "large": b["large"] <= a["large"],
            "interval": ci["covered"] >= 0.9 * ci["n"],
        }
    criteria["otros"] = {
        "base": new["base"]["298"]["hit"] > new["base"]["244"]["hit"],
        "clean": all(new[k]["298"]["fp"] == 0 for k in FRESH),
        "copies": all(z["298"]["fp"] == 0 for z in copies.values()),
        "frontier": not new["frontera"]["newUnder8"],
        "historicFP": not archive["newFP"],
        "historicLarge": not archive["newLarge"],
        "fast": not archive["lostFast"],
    }
    final = {
        "advance": all(all(v.values()) for v in criteria.values()),
        "criteria": criteria,
        "new": new,
        "copies": copies,
        "archive": archive,
        "fast": fast,
        "change": resample(primary, "244", "298"),
    }
    (ROOT / "Resultado299.json").write_text(
        json.dumps(final, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(criteria)
    for k, z in [*new.items(), *copies.items(), ("archivo", archive)]:
        print(
            k,
            *(
                str([z[j][f] for f in ["valid", "hit", "mae", "large", "fp"]])
                for j in ["244", "298"]
            ),
        )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    if "--exportar" in sys.argv:
        export()
    summary()
