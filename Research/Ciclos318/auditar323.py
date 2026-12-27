"""Verificación de las series, admisiones, errores compartidos e indistinguibilidad desde tablas."""

import json
from collections import Counter

import numpy as np

from informe323 import COPIES, ROOT, compare, datasets, read, report


def summary(rows):
    extra = [r for r in rows if not r["244"] and r["322"]]
    removed = [r for r in rows if r["244"] and not r["322"]]
    common = [r for r in rows if r["244"] and r["322"]]
    proposals = [r for r in rows if not r["244"] and (r["310"] or r["316"])]
    assert sum(bool(r["status"]) for r in rows) == len(proposals)
    changed = [r for r in common if r["route"] == "ajuste"]
    positive = [
        r for r in rows if r["T"] is not None and r["322"] and not compare(r, "322")[1]
    ]
    corrected = [r for r in changed if np.isfinite(compare(r, "322")[0])]

    def hit(r, ver):
        return compare(r, ver)[0] < 0.5

    return {
        "routes": dict(Counter(r["route"] for r in proposals)),
        "proposed": len(proposals),
        "proposedControls": sum(r["T"] is None for r in proposals),
        "previouslyRejected": sum(r["T"] is not None and not r["244"] for r in rows),
        "added": report(extra, "322"),
        "withdrawn": report(removed, "244"),
        "common": {k: report(common, k) for k in ("244", "322")},
        "changed": {k: report(changed, k) for k in ("244", "322")},
        "newHits": sum(hit(r, "322") and not hit(r, "244") for r in corrected),
        "lostHits": sum(hit(r, "244") and not hit(r, "322") for r in corrected),
        "under8": {
            k: sum((r["T"] or 0) >= 8 and bool(r[k]) and r[k]["t90"] < 8 for r in rows)
            for k in ("244", "316", "322")
        },
        "bias": float(np.mean([r["322"]["t90"] - r["T"] for r in positive]))
        if positive
        else None,
        "onsetMAE": float(
            np.mean([abs(r["322"]["onset"] - r["start"]) for r in positive])
        )
        if positive
        else None,
        "useful": {
            k: report(rows, k)["hit"] / sum(r["T"] is not None for r in rows)
            for k in ("244", "316", "322")
        },
    }


def failures(rows):
    out = []
    for r in rows:
        fp = [k for k in ["244", "316", "322"] if compare(r, k)[1]]
        large = [k for k in ["244", "316", "322"] if compare(r, k)[0] >= 1]
        wrong = bool(
            (r["T"] or 0) >= 8
            and r["322"]
            and r["322"]["t90"] < 8
            and (not r["244"] or r["244"]["t90"] >= 8)
        )
        if fp or ("322" in large and "244" not in large) or wrong:
            out.append(
                {
                    k: r[k]
                    for k in (
                        "serie",
                        "key",
                        "seed",
                        "arm",
                        "T",
                        "ceiling",
                        "route",
                        "status",
                        "prob",
                        "risk",
                        "guard",
                        "response",
                        "crf",
                        "floor",
                        "date",
                    )
                }
                | {
                    "times": {
                        k: r[k]["t90"] if r[k] else None for k in ("244", "316", "322")
                    },
                    "fp": fp,
                    "large": large,
                    "wrongBoundary": wrong,
                }
            )
    return out


def audit():
    by, archive = datasets()
    primary = by["examen"] + by["confirmacion"]
    fresh = primary + by["frontera"]
    copies = [r for k in COPIES for r in by[k]]
    assert len({(r["serie"], r["key"], r["arm"]) for r in copies}) == len(copies)
    counts = Counter((int((r["T"] - 6) * 2), r["moment"]) for r in primary if r["T"])
    assert len(counts) == 12 and set(counts.values()) == {64}
    parity = read(ROOT / "Paridad323.json")
    required = {
        r["key"]
        for r in fresh
        if bool(r["244"]) != bool(r["322"]) or compare(r, "322")[1]
    }
    checked = {r["key"] for r in parity}
    assert len(parity) == len(checked) and required <= checked <= {
        r["key"] for r in fresh
    }
    assert max(r["error"] for r in parity) < 0.001
    identity = read(ROOT / "Identidad323.json")
    index = {r["key"]: r for r in fresh}
    same = []
    for pair in identity["proofs"]:
        a, b = (index[pair[k]] for k in ["event", "control"])
        assert a["T"] and b["T"] is None and a["seed"] == b["seed"]
        for k in ("244", "316", "322"):
            assert bool(a[k]) == bool(b[k])
            if a[k]:
                assert abs(a[k]["t90"] - b[k]["t90"]) < 0.001
        same.append(
            {
                "seed": a["seed"],
                "T": a["T"],
                "recovery": 1 - b["ceiling"],
                "decision": a["322"],
            }
        )
    groups = {
        "principal": primary,
        "frontera": by["frontera"],
        "fresh": fresh,
        "archivo": archive,
        "copies": copies,
        "motion": [r for r in primary if r["arm"] in ("movimiento", "ambos")],
        "slow": [r for r in primary if (r["T"] or 0) >= 7.5],
    }
    out = {
        "byGroup": {k: summary(v) for k, v in groups.items()},
        "failures": {k: failures(groups[k]) for k in ("fresh", "archivo", "copies")},
        "indistinguishable": same,
        "parity": {
            "n": len(parity),
            "required": len(required),
            "max": max(r["error"] for r in parity),
        },
    }
    (ROOT / "Auditoria323.json").write_text(
        json.dumps(out, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    print(
        out["parity"], out["byGroup"]["principal"]["routes"], out["indistinguishable"]
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    audit()
