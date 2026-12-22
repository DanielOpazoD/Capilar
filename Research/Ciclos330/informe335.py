"""Tablas por mano desde el CSV. No se necesitan los videos ni los pesos."""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent / "Ciclos282"))
from metricas287 import compare, report

CSV = ROOT / "Tomas335.csv"
MODELS = ("244", "316", "328", "334")
FRESH = ("frontera", "codec", "reto")
BASIC = [
    "serie",
    "seed",
    "key",
    "arm",
    "format",
    "sourceKey",
    "slot",
    "glove",
    "start",
    "T",
    "ceiling",
    "contrast",
    "crf",
    "moment",
    "stop",
    "virtual",
    "route",
    "side",
]
SIGNALS = [
    "p",
    "floor",
    "lateP",
    "clock",
    "sd",
    "q90",
    "risk8",
    "upper",
    "baseNet",
    "density",
    "ordinal",
    "hard",
    "hardMin",
    "diffuse",
    "sign",
    "trend",
    "event",
    "p8",
    "timing",
]
CLOCK = ("t90", "onset", "at", "lo", "hi")


def export():
    from archivo333 import records
    from evaluar335 import TARGET, label

    header = BASIC + SIGNALS + [k + "_" + t for k in MODELS for t in CLOCK]
    with CSV.open("w", newline="") as out:
        w = csv.DictWriter(out, header, lineterminator="\n")
        w.writeheader()
        for name in [*FRESH, *map(label, records())]:
            for row in json.loads((TARGET / (name + ".json")).read_text()):
                r = {k: row.get(k) for k in BASIC}
                r["serie"] = name
                r.update({k: row["obs"].get(k) for k in SIGNALS})
                for k in MODELS:
                    r.update({k + "_" + t: (row[k] or {}).get(t) for t in CLOCK})
                w.writerow(r)


def read():
    by = defaultdict(list)
    with CSV.open() as f:
        for row in csv.DictReader(f):
            r = {k: row[k] for k in BASIC}
            for k in ("T", "start", "side", "stop", "ceiling", "virtual", *SIGNALS):
                r[k] = float(row[k]) if row[k] else None
            for k in MODELS:
                r[k] = {
                    t: float(row[k + "_" + t]) for t in CLOCK if row[k + "_" + t]
                } or None
            assert bool(r["334"]) == (r["side"] is not None)
            by[r["serie"]].append(r)
    assert len(by) == 75
    history = [r for k, rows in by.items() if k not in FRESH for r in rows]
    assert len(history) == 50400
    ids = set()
    for name, n, h in zip(FRESH, (768, 384, 192), (96, 96, 48), strict=True):
        rows = by[name]
        hands = {r["seed"] for r in rows}
        assert not ids & hands and len(hands) == h
        ids.update(hands)
        assert len(rows) == len({r["key"] for r in rows}) == n
        assert sum(r["T"] is not None for r in rows) == n // 2
        assert sum((r["T"] or 0) >= 8 for r in rows) == n // 4
    assert not ids & {r["seed"] for r in history}
    return by, history


def row_stats(r, k):
    err, fp = compare(r, k)
    valid = np.isfinite(err)
    side = (
        (r["side"] if k == "334" else (1 if r[k]["t90"] >= 8 else -1)) if valid else 0
    )
    late = (r["T"] or 0) >= 8
    right = bool(side and ((side > 0) == late))
    return np.array(
        [
            r["T"] is not None,
            valid,
            err < 0.5,
            err if valid else 0.0,
            side != 0,
            right,
            right and err < 0.5,
            side < 0 and late,
            side > 0 and not late,
            fp,
            err >= 1,
            late and valid,
            valid and r[k].get("lo", 100) <= r["T"] <= r[k].get("hi", -1),
        ],
        dtype=float,
    )


def summary(rows, k):
    z = report(rows, k)
    values = np.stack([row_stats(r, k) for r in rows])
    n, v, h, _, dec, right, joint, under, over, fp, big, late, cov = (
        values.sum(0).astype(int).tolist()
    )
    assert [n, v, h, fp, big] == [
        z[a] for a in ("positive", "valid", "hit", "fp", "large")
    ]
    z.update(
        definite=dec,
        correctSide=right,
        ambiguous=v - dec,
        joint=joint,
        under=under,
        over=over,
        actualLateMeasured=late,
        intervalCovered=cov if k == "334" else None,
        jointCoverage=joint / n if n else None,
        definiteCoverage=dec / n if n else None,
        alarmHands=len({r["seed"] for r in rows if compare(r, k)[1]}),
    )
    return z


def pack(rows):
    out = {k: summary(rows, k) for k in MODELS}
    for name, condition in [
        ("newFP", lambda r, k: compare(r, k)[1]),
        ("newLarge", lambda r, k: compare(r, k)[0] >= 1),
        ("lostFast", lambda r, k: (r["T"] or 0) < 3 and not compare(r, k)[0] < 0.5),
    ]:
        out[name] = [
            [r["serie"], r["seed"], r["key"], r["arm"]]
            for r in rows
            if condition(r, "334") and not condition(r, "244")
        ]
    out["routes"] = dict(Counter(r["route"] for r in rows))
    out["missed"] = dict(Counter(r["route"] for r in rows if r["T"] and not r["334"]))
    return out


def bootstrap(rows):
    by = defaultdict(lambda: np.zeros((2, 13)))
    for r in rows:
        for i, k in enumerate(("244", "334")):
            by[r["seed"]][i] += row_stats(r, k)
    rng = np.random.default_rng(330334)
    groups = np.stack(list(by.values()))
    draws = rng.multinomial(len(by), np.full(len(by), 1 / len(by)), 20000)
    z = (draws @ groups.reshape(len(by), -1)).reshape(len(draws), 2, 13)
    n, v, h, s, dec, right, joint = np.moveaxis(z[:, :, :7], 2, 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        vals = {
            "coverage": v / n,
            "hit": h / n,
            "mae": s / v,
            "definite": dec / n,
            "right": right / n,
            "joint": joint / n,
        }
    return {
        k: np.nanquantile(w[:, 1] - w[:, 0], [0.025, 0.975]).tolist()
        for k, w in vals.items()
    }


def challenge(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["seed"]].append(r)
    out = {}
    for k in MODELS:
        deltas = []
        joint = []
        for group in by.values():
            a, b, c, d = sorted(group, key=lambda r: int(r["slot"]))
            assert a["T"] == 7.7 and b["T"] == 8.3 and not c["T"] and not d["T"]
            if np.isfinite(compare(a, k)[0] + compare(b, k)[0]):
                deltas.append(b[k]["t90"] - a[k]["t90"])
                joint.append(int(row_stats(a, k)[6] * row_stats(b, k)[6]))
        out[k] = {
            "both": len(deltas),
            "separated": int(sum(v >= 0.3 for v in deltas)),
            "wrongOrder": int(sum(v <= 0 for v in deltas)),
            "jointBoth": sum(joint),
            "mean": float(np.mean(deltas)) if deltas else None,
            "ideal": 0.6,
        }
    return out


def criteria(primary, full, archive):
    result = {}
    for name in ["frontera", "rgb"]:
        a, b = primary[name]["244"], primary[name]["334"]
        result[name] = {
            "coverage": b["valid"] > a["valid"],
            "hits": b["hit"] > a["hit"],
            "precision": b["precision"] >= a["precision"],
            "mae": b["mae"] <= a["mae"],
            "sides": b["correctSide"] >= a["correctSide"],
            "under": b["under"] <= a["under"],
            "over": b["over"] <= a["over"],
            "interval": b["intervalCovered"] >= 0.9 * b["valid"] and b["valid"] > 0,
        }
    result["controls"] = {
        "zeroFresh": full["334"]["fp"] == 0,
        "archive": not archive["newFP"],
        "large": not full["newLarge"] and not archive["newLarge"],
        "fast": not archive["lostFast"],
    }
    return result


def main():
    by, history = read()
    groups = {"frontera": by["frontera"], "reto": by["reto"]}
    for fmt in ("mp4", "rgb"):
        v = [r for r in by["codec"] if r["format"] == fmt]
        assert len(v) == len({r["sourceKey"] for r in v}) == 192
        groups[fmt] = v
    for arm in ("limpio", "luz", "movimiento", "ambos"):
        groups[arm] = [r for r in by["frontera"] if r["arm"] == arm]
    for glove in ("True", "False"):
        groups["glove" + glove] = [r for r in by["frontera"] if r["glove"] == glove]
    fresh = [r for k in FRESH for r in by[k]]
    main = {k: pack(v) for k, v in groups.items()}
    full = pack(fresh)
    archive = pack(history)
    decisions = criteria(main, full, archive)
    out = {
        "advance": all(all(d.values()) for d in decisions.values()),
        "criteria": decisions,
        "new": main,
        "full": full,
        "archive": archive,
        "paired": challenge(by["reto"]),
        "uncertainty": {
            k: bootstrap(groups[k]) for k in ("frontera", "mp4", "rgb", "reto")
        },
    }
    (ROOT / "Resultado335.json").write_text(
        json.dumps(out, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    print(decisions)
    for name, z in [*main.items(), ("full", full), ("archive", archive)]:
        print(
            name,
            [
                (
                    k,
                    *[
                        z[k][a]
                        for a in (
                            "valid",
                            "hit",
                            "correctSide",
                            "under",
                            "over",
                            "ambiguous",
                            "joint",
                            "fp",
                            "large",
                            "mae",
                        )
                    ],
                )
                for k in ("244", "334")
            ],
        )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    if "--exportar" in sys.argv:
        export()
    main()
