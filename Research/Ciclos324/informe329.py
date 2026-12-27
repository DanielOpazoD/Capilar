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

FRESH = ("examen", "codec", "frontera")
FORMATS = ("mp4", "rgb", "hevc", "yuv444")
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
    "route",
    "format",
    "sourceKey",
    "crf",
    "moment",
    "ceiling",
]
DATES = ["244", "316", "328"]
DIAG = [
    "p",
    "lateP",
    "floor",
    "clock",
    "sd",
    "q90",
    "confidence",
    "quality",
    "risk8",
    "shortfall",
    "upper",
    "stopP",
    "stopLate",
    "lossP",
    "lossLate",
    "baseline",
    "direct",
    "end",
    "guard",
    "cross",
    "correct",
]
CSV = ROOT / "Tomas329.csv"


def export():
    from evaluar329 import RESULTS as DEST
    from evaluar329 import archive

    OLD = archive()

    fields = (
        FIELDS
        + [k + "_" + v for k in DATES for v in ("t90", "onset", "at", "lo", "hi")]
        + DIAG
    )
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        for serie in [*FRESH, *OLD]:
            for r in read(DEST / (serie + ".json")):
                vals = {k: r.get(k) for k in FIELDS}
                signals = r.get("sensors", {})
                vals.update({k: signals.get(k) for k in DIAG})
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
    for k in ("T", "start", "contrast", "ceiling", "moment", *DIAG):
        out[k] = float(r[k]) if r[k] else None
    for k in DATES:
        out[k] = {
            v: float(r[k + "_" + v])
            for v in ("t90", "onset", "at", "lo", "hi")
            if r[k + "_" + v]
        } or None
    return out


def intervals(rows):
    valid = [r for r in rows if np.isfinite(compare(r, "328")[0])]
    width = []
    hands = defaultdict(list)
    covered = 0
    for r in valid:
        ev = r["328"]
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


def pack(rows, keys=("244", "316", "328")):
    result = {k: report(rows, k) for k in keys}
    result["interval"] = intervals(rows)
    result["paired"] = matched(rows, "244", "328")
    result["vs316"] = matched(rows, "316", "328")
    result["route"] = dict(Counter(r["route"] for r in rows))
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
            [r.get("serie", ""), r["key"], r.get("arm")]
            for r in rows
            if invalid(r, "328") and not invalid(r, "244")
        ]
    result["lostFast"] = [
        r["key"]
        for r in rows
        if r["T"] is not None
        and r["T"] < 3
        and compare(r, "244")[0] < 0.5
        and not compare(r, "328")[0] < 0.5
    ]
    return result


def datasets():
    by = defaultdict(list)
    with CSV.open() as f:
        for row in csv.DictReader(f):
            r = parse(row)
            by[r["serie"]].append(r)
    archive = [r for k, v in by.items() if k not in FRESH for r in v]
    assert len(archive) == 48096 and len(by) == 72
    assert len({r["seed"] for k in FRESH for r in by[k]}) == 288
    assert not {r["seed"] for r in archive} & {r["seed"] for k in FRESH for r in by[k]}
    for name in FRESH:
        rows = by[name]
        assert len({r["key"] for r in rows}) == len(rows) == 768
        assert len({r["seed"] for r in rows}) == 96
        assert sum(r["T"] is not None for r in rows) == 384
    for rows in by.values():
        for r in rows:
            if r["244"] and r["328"]:
                assert all(r["244"][v] == r["328"][v] for v in ("t90", "at", "onset"))
            if r["328"] and not r["244"]:
                assert r["route"] == "adicional" and r["328"]["hi"] < 8
    return by, archive


def conditions(new, archive):
    checks = {}
    for name in ("examen", "rgb"):
        z = new[name]
        a, b = z["244"], z["328"]
        c = z["interval"]
        checks[name] = {
            "coverage": b["valid"] > a["valid"],
            "hit": b["hit"] > a["hit"],
            "precision": b["precision"] >= a["precision"],
            "mae": b["mae"] <= a["mae"],
            "interval": c["n"] > 0 and c["covered"] >= 0.90 * c["n"],
        }
    checks["safety"] = {
        "fresh": all(new[k]["328"]["fp"] == 0 for k in FRESH),
        "history": not archive["newFP"],
        "boundary": not new["frontera"]["newUnder8"],
        "fast": not archive["lostFast"],
        "large": not any(z["newLarge"] for z in [archive, *(new[k] for k in FRESH)]),
    }
    return checks


def summary():
    by, history = datasets()
    primary = by["examen"]
    groups = {k: by[k] for k in FRESH}
    for codec in FORMATS:
        rows = [r for r in by["codec"] if r["format"] == codec]
        assert len(rows) == len({r["sourceKey"] for r in rows}) == 192
        groups[codec] = rows
    groups["desde8"] = [r for r in by["frontera"] if (r["T"] or 0) >= 8]
    for arm in ("limpio", "luz", "movimiento", "ambos"):
        groups[arm] = [r for r in primary if r["arm"] == arm]
        assert len(groups[arm]) == 192
    for tag in ("True", "False"):
        groups["guante" + tag] = [r for r in primary if r["glove"] == tag]
    for start in np.arange(6.0, 8.0, 0.5):
        group = [
            r for r in primary if r["T"] is not None and start <= r["T"] < start + 0.5
        ]
        assert len(group) == 96
        groups[str(start)] = group
    new = {k: pack(v) for k, v in groups.items()}
    archive = pack(history)
    copies = pack([r for r in history if r["serie"].startswith("copias")])
    assert copies["328"]["total"] == 1056
    criteria = conditions(new, archive)
    effects = {
        k: resample([dict(r, bank="estres") for r in groups[k]], "244", "328")
        for k in ("examen", "rgb")
    }
    result = {
        "advance": all(all(v.values()) for v in criteria.values()),
        "criteria": criteria,
        "new": new,
        "archive": archive,
        "copies": copies,
        "fresh": pack([r for k in FRESH for r in by[k]]),
        "change": effects,
    }
    (ROOT / "Resultado329.json").write_text(
        json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    print(criteria)
    for name, z in [*new.items(), ("archivo", archive), ("copias", copies)]:
        print(
            name,
            *(
                tuple(z[k][x] for x in ("valid", "hit", "large", "fp", "mae"))
                for k in DATES
            ),
        )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    if "--exportar" in sys.argv:
        export()
    summary()
