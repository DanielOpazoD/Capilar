"""Auditar diseño y tiempos de referencia sin consultar inferencias del lector."""

import json
from collections import Counter
from hashlib import sha256

import numpy as np

import banco502 as b
from colisiones502 import HERE


def distribution(rows):
    active = [r for r in rows if r["case"] == "llega" and r["crf"] == 0]
    stops = [r for r in rows if r["case"] == "detenida" and r["crf"] == 0]
    assert len(active) == len(stops) == len(rows) // 9
    assert all(r["seed"] == s["seed"] for r, s in zip(active, stops, strict=True))
    result = {}
    for name, test in [
        ("all", lambda r: True),
        ("long", lambda r: r["T"] >= 8),
        ("near", lambda r: 7.5 <= r["T"] <= 8.5),
        ("lower", lambda r: 7.5 <= r["T"] < 8),
        ("upper", lambda r: 8 <= r["T"] <= 8.5),
        ("before", lambda r: r["T"] < 8),
        ("early", lambda r: r["T"] < 7.5),
        ("late", lambda r: r["T"] > 8.5),
    ]:
        g = [r for r in active if test(r)]
        rr = [s for r, s in zip(active, stops, strict=True) if test(r)]
        counts = {
            field: dict(Counter(r[field] for r in g))
            for field in [
                "target",
                "fingers",
                "neighbor",
                "glove",
                "motion",
                "family",
                "light",
                "contrast",
                "cell",
                "band",
            ]
        }
        counts["limit"] = dict(Counter(r["limit"] for r in rr))
        for fields in [("neighbor", "glove"), ("neighbor", "glove", "motion")]:
            counts["+".join(fields)] = sum(all(r[f] for f in fields) for r in g)
        timing = {}
        for k in [
            "85.0",
            "88.5",
            "89.0",
            "89.5",
            "90.0",
            "90.5",
            "91.0",
            "92.5",
            "95.0",
        ]:
            times = [
                (r["crossings"][k], r["T"]) for r in g if r["crossings"][k] is not None
            ]
            timing[k] = {
                "n": len(times),
                "avgDelta": round(float(np.mean([t - a for t, a in times])), 6)
                if times
                else None,
                "nLate": sum(t >= 8 for t, _ in times),
                "nControl": sum(r["crossings"][k] is not None for r in rr),
            }
        t = [r["T"] for r in g]
        result[name] = {
            "hands": len(g),
            "min": min(t),
            "max": max(t),
            "counts": counts,
            "timing": timing,
        }
    # Margen que admitiría el reloj constante de 8 s, sin leer ninguna imagen.
    frames = [round(r["T"] * 30) for r in active]
    result["constant8"] = {
        "withinHalfStrict": sum(abs(i - 240) < 15 for i in frames),
        "withinHalfInclusive": sum(abs(i - 240) <= 15 for i in frames),
        "withinQuarterStrict": sum(2 * abs(i - 240) < 15 for i in frames),
        "mae": sum(abs(i - 240) for i in frames) / (30 * len(frames)),
        "nearMAE": sum(abs(i - 240) for i in frames if 225 <= i <= 255)
        / (30 * result["near"]["hands"]),
        "beforeSix": sum(i < 180 for i in frames),
        "sixToLowerBand": sum(180 <= i < 225 for i in frames),
    }
    truth = Counter(r["sha"] for r in rows)
    result["files"] = {
        "rows": len(rows),
        "rgbFrames": sum(r["frames"] for r in rows if r["crf"] == 0),
        "uniqueSHA": len(truth),
        "identical": sorted([r["key"] for r in rows if truth[r["sha"]] > 1]),
    }
    return result


def main():
    b.verify_identity()
    groups = {
        k: [r for s in seeds for r in b.validate(s)] for k, seeds in b.GROUPS.items()
    }
    reserved = groups["examen"] + groups["replica"] + groups["extra"]
    groups["reserved"] = reserved
    report = {k: distribution(rows) for k, rows in groups.items()}
    report["references"] = [
        {
            "seed": r["seed"],
            "tag": tag,
            "cell": r["cell"],
            "T": r["T"],
            "limit": group[i + 3]["limit"],
            "glove": r["glove"],
            "motion": r["motion"],
            "arm": b.design(r["seed"])["arm"],
            "neighbor": r["neighbor"],
            "family": r["family"],
            "light": r["light"],
            "contrast": r["contrast"],
            "target": r["target"],
            "fingers": r["fingers"],
        }
        for tag, group in groups.items()
        if tag != "reserved"
        for i, r in enumerate(group)
        if r["case"] == "llega" and r["crf"] == 0
    ]
    assert [
        report["reserved"][k]["hands"] for k in ("early", "lower", "upper", "late")
    ] == [12, 16, 24, 12]
    report["proof"] = sha256(
        b"".join(
            (b.ROOT / "meta" / f"{s}.json").read_bytes()
            for seeds in b.GROUPS.values()
            for s in seeds
        )
    ).hexdigest()
    (HERE / "Auditoria502.json").write_text(
        json.dumps(report, allow_nan=False, indent=2) + "\n"
    )
    print(report["reserved"]["all"])
    print(report["reserved"]["long"])
    print(report["reserved"]["files"])


if __name__ == "__main__":
    main()
