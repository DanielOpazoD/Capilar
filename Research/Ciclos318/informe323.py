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
    "route",
    "status",
    "track",
    "via",
    "crf",
    "prior",
    "valid",
    "stable",
    "clear",
    "moment",
    "ceiling",
]
DATES = ["244", "310", "316", "322"]
DIAG = [
    "prob",
    "floor",
    "date",
    "score",
    "sd",
    "risk",
    "upper",
    "lower",
    "variation",
    "guard",
    "response",
    "advantage",
    "displacement",
    "expectedOld",
    "expectedPrint",
    "radius",
    "drift",
    "spread",
] + [k + str(i) for i in range(4) for k in "tpc"]
CSV = ROOT / "Tomas323.csv"


def export():
    from evaluar323 import RESULTS as DEST
    from evaluar323 import archive

    OLD = archive()

    fields = (
        FIELDS
        + [k + "_" + v for k in DATES for v in ("t90", "onset", "at", "lo", "hi")]
        + DIAG
    )
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        for serie in [*FRESH, "copias311", "copias299", "copias305", *OLD]:
            for r in read(DEST / (serie + ".json")):
                vals = {k: r.get(k) for k in FIELDS}
                signals = r.get("sensors", {})
                vals.update({k: signals.get(k) for k in DIAG + ["status"]})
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
    valid = [r for r in rows if np.isfinite(compare(r, "322")[0])]
    width = []
    hands = defaultdict(list)
    covered = 0
    for r in valid:
        ev = r["322"]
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


def pack(rows, keys=("244", "316", "322")):
    result = {k: report(rows, k) for k in keys}
    result["interval"] = intervals(rows)
    result["paired"] = matched(rows, "244", "322")
    result["vs316"] = matched(rows, "316", "322")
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
            if invalid(r, "322") and not invalid(r, "244")
        ]
    result["lostFast"] = [
        r["key"]
        for r in rows
        if r["T"] is not None
        and r["T"] < 3
        and compare(r, "244")[0] < 0.5
        and not compare(r, "322")[0] < 0.5
    ]
    return result


COPIES = ("copias311", "copias299", "copias305")
VERSIONS = ("244", "316", "322")


def datasets():
    by = defaultdict(list)
    with CSV.open() as f:
        for row in csv.DictReader(f):
            r = parse(row)
            by[r["serie"]].append(r)
    assert len(by) == 69 and sum(len(rows) for rows in by.values()) == 48096
    assert all(len(by[k]) == n for k, n in zip(COPIES, [192, 480, 384]))
    archive = [r for k, rows in by.items() if k not in FRESH + COPIES for r in rows]
    assert len(archive) == 44736
    assert not {r["seed"] for r in archive} & {r["seed"] for k in FRESH for r in by[k]}
    assert len({r["seed"] for k in FRESH for r in by[k]}) == 288
    for k in FRESH:
        rows = by[k]
        assert len({r["key"] for r in rows}) == len(rows) == 768
        assert len({r["seed"] for r in rows}) == 96
        assert sum(r["T"] is not None for r in rows) == 384
    for rows in by.values():
        for r in rows:
            if r["244"] and r["322"]:
                delta = abs(r["244"]["t90"] - r["322"]["t90"])
                assert delta <= 0.150001
                assert (r["244"]["t90"] >= 8) == (r["322"]["t90"] >= 8)
                if r["route"] != "ajuste":
                    assert delta < 1e-6
            if r["322"] and not r["244"]:
                assert r["route"] == "adicional" and r["status"] == "ok"
    return by, archive


def conditions(new, archive, copies):
    checks = {}
    for name in FRESH[:2]:
        z = new[name]
        a, b = z["244"], z["322"]
        c = z["interval"]
        checks[name] = {
            "coverage": b["valid"] > a["valid"],
            "hit": b["hit"] > a["hit"],
            "precision": b["precision"] >= a["precision"],
            "mae": b["mae"] <= a["mae"],
            "interval": c["n"] > 0 and c["covered"] >= 0.9 * c["n"],
        }
    checks["safety"] = {
        "fresh": all(new[k]["322"]["fp"] == 0 for k in FRESH),
        "archive": not archive["newFP"],
        "copies": not any(z["newFP"] for z in copies.values()),
        "boundary": not new["frontera"]["newUnder8"],
        "fast": not archive["lostFast"],
        "big": not any(
            z["newLarge"] for z in [archive, *copies.values(), *(new[k] for k in FRESH)]
        ),
    }
    checks["priorities"] = {
        k: new[k]["322"]["hit"] > new[k]["244"]["hit"] for k in ["base", "enMovimiento"]
    }
    return checks


def summary():
    by, history = datasets()
    primary = by["examen"] + by["confirmacion"]
    conditions_map = {
        "ambos": primary,
        "enMovimiento": [r for r in primary if r["arm"] in ("movimiento", "ambos")],
        "base": [r for r in primary if r["contrast"] == 1],
        "alto": [r for r in primary if r["contrast"] > 1],
        "desde8": [r for r in by["frontera"] if (r["T"] or 0) >= 8],
        "guante": [r for r in primary if r["glove"] == "True"],
        "sinGuante": [r for r in primary if r["glove"] == "False"],
    }
    for arm in ["limpio", "luz", "movimiento", "ambos"]:
        conditions_map["mixto" if arm == "ambos" else arm] = [
            r for r in primary if r["arm"] == arm
        ]
    for start in [0.1, 0.5, 1.1]:
        rows = [r for r in conditions_map["enMovimiento"] if r["moment"] == start]
        assert len(rows) == 256
        conditions_map["inicio" + str(start)] = rows
    for b in range(4):
        lo = 6 + 0.5 * b
        rows = [r for r in primary if r["T"] is not None and lo <= r["T"] < lo + 0.5]
        assert len(rows) == 192
        conditions_map[str(lo)] = rows
    for crf in sorted({r["crf"] for r in primary}):
        conditions_map["crf" + crf] = [r for r in primary if r["crf"] == crf]
    new = {
        k: pack(v) for k, v in [*((k, by[k]) for k in FRESH), *conditions_map.items()]
    }
    copies = {}
    for k in COPIES:
        for name in sorted({r["arm"] for r in by[k]}):
            v = [r for r in by[k] if r["arm"] == name]
            assert len(v) == (48 if k == "copias311" else 96)
            copies[k + "_" + name] = pack(v)
    archive = pack(history)
    recent = pack(
        [r for r in history if r["serie"] in ("examen317", "confirmacion317")]
    )
    previousLight = pack(
        [r for k in COPIES[1:] for r in by[k] if r["arm"] not in ("neutral", "placebo")]
    )
    criteria = conditions(new, archive, copies)
    final = {
        "advance": all(all(v.values()) for v in criteria.values()),
        "criteria": criteria,
        "new": new,
        "copies": copies,
        "archive": archive,
        "recent": recent,
        "previousLight": previousLight,
        "fresh": pack([r for k in FRESH for r in by[k]]),
        "allCopies": pack([r for k in COPIES for r in by[k]]),
        "change": resample(primary, "244", "322"),
    }
    (ROOT / "Resultado323.json").write_text(
        json.dumps(final, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    print(criteria)
    for k, z in [
        *new.items(),
        *copies.items(),
        ("archivo", archive),
        ("anterior", recent),
        ("luz previa", previousLight),
    ]:
        print(
            k,
            *(
                [z[j][f] for f in ["valid", "hit", "mae", "fp", "large"]]
                for j in VERSIONS
            ),
        )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    if "--exportar" in sys.argv:
        export()
    summary()
