"""Desglose posterior al cierre, sin cambiar la regla 304 ni publicar cifras nuevas."""

import csv
import functools
import json
import operator
import sys
from collections import Counter, defaultdict

import numpy as np

from informe305 import CSV, FRESH, ROOT, compare, matched, parse, report

ARCHIVE = ROOT / "Historico298.csv"
KEYS = ("244", "298", "304")


def load():
    with CSV.open() as f:
        rows = [parse(r) for r in csv.DictReader(f)]
    groups = defaultdict(list)
    for r in rows:
        k = r["serie"]
        groups[k if k in (*FRESH, "copias", "copias299") else "archivo"].append(r)
    assert len(groups["archivo"]) == 37824 and len(rows) == 40992
    return groups


def export(archive):
    keys = {(r["serie"], r["key"]): r for r in archive}
    seen = set()
    fields = ["serie", "key", "298_t90", "298_onset", "298_at"]
    output = []
    with (ROOT.parent / "Ciclos294/Tomas299.csv").open() as f:
        for r in csv.DictReader(f):
            if r["serie"] == "copias":
                continue
            if r["serie"] in FRESH:
                r["serie"] += "299"
            key = r["serie"], r["key"]
            assert key not in seen
            seen.add(key)
            row = keys[key]
            assert row["seed"] == r["seed"] and row["T"] == (
                float(r["T"]) if r["T"] else None
            )
            assert bool(row["244"]) == bool(r["244_t90"])
            if row["244"]:
                assert abs(row["244"]["t90"] - float(r["244_t90"])) < 1e-5
            if r["298_t90"]:
                output.append({k: r[k] for k in fields})
    assert set(keys) == seen
    with ARCHIVE.open("w") as f:
        writer = csv.DictWriter(f, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)


def add(archive):
    keys = {(r["serie"], r["key"]): r for r in archive}
    with ARCHIVE.open() as f:
        for r in csv.DictReader(f):
            row = keys[(r["serie"], r["key"])]
            assert row["298"] is None
            row["298"] = {k: float(r["298_" + k]) for k in ("t90", "onset", "at")}
    assert sum(bool(r["298"]) for r in archive) == 4087


def recognition(rows):
    pairs = defaultdict(dict)
    for r in rows:
        pair = pairs[r["seed"], r["arm"]]
        assert (r["T"] is not None) not in pair
        pair[r["T"] is not None] = r
    assert all(len(v) == 2 for v in pairs.values())
    usable = [
        (item[True], item[False])
        for item in pairs.values()
        if all(v["prob"] is not None for v in item.values())
    ]
    out = {"pairs": len(pairs), "usable": len(usable)}
    for k in ("prob", "baseP", "fixedP", "event"):
        out[k] = {
            "ordered": sum(p[k] > n[k] for p, n in usable),
            "ties": sum(p[k] == n[k] for p, n in usable),
            "positive95": sum(
                r[k] is not None and r[k] > 0.95 and r["T"] is not None for r in rows
            ),
            "control95": sum(
                r[k] is not None and r[k] > 0.95 and r["T"] is None for r in rows
            ),
        }

    def clocks(selected):
        if not selected:
            return {"n": 0}
        z = {"n": len(selected)}
        for k in ("date", "fixedT", "baseT", "proposal"):
            error = np.array([r[k] - r["T"] for r in selected])
            z[k] = {
                "mae": float(abs(error).mean()),
                "bias": float(error.mean()),
                "hit": int((abs(error) < 0.5).sum()),
                "large": int((abs(error) >= 1).sum()),
            }
        return z

    actual = [r for r in rows if r["T"] is not None]
    out["decisions"] = dict(Counter(r["via"] for r in actual))
    out["timing"] = clocks([r for r in actual if r["date"] is not None])
    out["detectedButRejected"] = clocks(
        [
            r
            for r in actual
            if not r["304"] and r["prob"] is not None and r["prob"] > 0.95
        ]
    )
    return out


def failures(rows):
    vals = []
    for r in rows:
        before, wasfp = compare(r, "244")
        after, fp = compare(r, "304")
        reason = None
        if fp:
            reason = "heredado" if wasfp else "alarma nueva"
        elif after >= 1 and not before >= 1:
            reason = "error grande nuevo"
        elif before < 0.5 and r["T"] < 3 and not after < 0.5:
            reason = "rápido perdido"
        if reason:
            vals.append(
                dict(
                    reason=reason,
                    **{
                        k: r[k]
                        for k in (
                            "serie",
                            "seed",
                            "key",
                            "arm",
                            "slot",
                            "T",
                            "via",
                            *KEYS,
                            "prob",
                            "tail",
                            "joint",
                            "event",
                            "date",
                            "shaft",
                        )
                    },
                )
            )
    return vals


def results(a):
    z = {k: report(a, k) for k in KEYS}
    for v in ("244", "298"):
        z["vs" + v] = matched(a, v, "304")
        z["newFPvs" + v] = [
            r["key"] for r in a if compare(r, "304")[1] and not compare(r, v)[1]
        ]
        z["newLargevs" + v] = [
            r["key"]
            for r in a
            if compare(r, "304")[0] >= 1 and not compare(r, v)[0] >= 1
        ]
    return z


def change(rows):
    common = [r for r in rows if r["244"] and r["304"]]
    assert all(r["244"]["t90"] == r["304"]["t90"] for r in common)
    return {
        k: report(
            [r for r in rows if r["via"] == k], "304" if k == "adicional" else "244"
        )
        for k in ("adicional", "iluminación", "sesgo compartido")
    }


def run():
    groups = load()
    if "--exportar" in sys.argv:
        export(groups["archivo"])
    add(groups["archivo"])
    primary = groups["examen"] + groups["confirmacion"]
    altered = [r for r in groups["copias"] if r["arm"] != "neutral"]
    previous = [
        r for r in groups["copias299"] if r["arm"] not in ("neutral", "placebo")
    ]
    summary = {
        "alarmas_y_errores": failures(
            functools.reduce(operator.iadd, groups.values(), [])
        )
    }
    subsets = {
        "principal": primary,
        "frontera": groups["frontera"],
        "archivo": groups["archivo"],
        "luzAnterior": previous,
        "luzNueva": altered,
        "base": [r for r in primary if r["contrast"] == 1],
        "alto": [r for r in primary if r["contrast"] > 1],
    }
    for g in ("False", "True"):
        subsets["guantes" + g] = [r for r in primary if r["glove"] == g]
    for band in range(4):
        lo = 6 + band / 2
        subsets[str(lo)] = [
            r for r in primary if r["T"] is not None and lo <= r["T"] < lo + 0.5
        ]
    for name, rows in subsets.items():
        item = results(rows)
        item["routes"] = change(rows)
        if name in ("base", "alto", "principal", "frontera"):
            item["separation"] = recognition(rows)
        summary[name] = item
        print(
            name,
            *(
                [item[k][field] for field in ("valid", "hit", "fp", "large")]
                for k in KEYS
            ),
        )
    (ROOT / "Auditoria305.json").write_text(
        json.dumps(summary, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    run()
