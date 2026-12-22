"""Diagnósticos de transferencia por pares. No decide admisiones ni ajusta parámetros."""

import json
import sys
from collections import Counter

import numpy as np

from informe311 import COPIES, FRESH, ROOT, VERSIONS, compare, datasets, pack


def families(rows):
    by = {(r["seed"], r["arm"], r["T"] is not None): r for r in rows}
    assert len(by) == len(rows) == 1536
    valid = [r for r in rows if r["prob"] is not None]
    usable = [r for r in valid if r["T"] is not None]
    controls = [r for r in valid if r["T"] is None]
    paired = []
    movement = []
    for r in valid:
        pos = r["T"] is not None
        if pos:
            c = by[r["seed"], r["arm"], False]
            if c["prob"] is not None:
                paired.append((r, c))
        if r["arm"] in ("limpio", "luz"):
            k = "movimiento" if r["arm"] == "limpio" else "ambos"
            m = by[r["seed"], k, pos]
            if m["prob"] is not None:
                movement.append((r, m))
    result = {}
    for k in list(range(4)) + [None]:
        p = "prob" if k is None else "p" + str(k)
        t = "clock" if k is None else "t" + str(k)
        excess = np.array([r[p] - c[p] for r, c in paired])
        errors = np.array([abs(r[t] - r["T"]) for r in usable])
        negative = np.array([r[p] for r in controls])
        positive = np.array([r[p] for r in usable])
        dp = np.array([abs(r[p] - m[p]) for r, m in movement if r["T"] is None])
        dt = np.array([abs(r[t] - m[t]) for r, m in movement if r["T"] is not None])
        result[p] = {
            "paired": len(paired),
            "higher": int((excess > 0).sum()),
            "ties": int((excess == 0).sum()),
            "controls": len(controls),
            "highControl": int((negative > 0.95).sum()),
            "p995": float(np.quantile(negative, 0.995)),
            "positives": len(usable),
            "highPositive": int((positive > 0.95).sum()),
            "mae": float(errors.mean()),
            "hits": int((errors < 0.5).sum()),
            "large": int((errors >= 1).sum()),
            "negativePairs": len(dp),
            "moves": int((dp > 0.05).sum()),
            "maxChange": float(dp.max()),
            "positivePairs": len(dt),
            "medianShift": float(np.median(dt)),
            "p90Shift": float(np.quantile(dt, 0.90)),
        }
    return result


def movement(rows):
    by = {(r["seed"], r["arm"], r["T"] is not None): r for r in rows}
    pairs = [
        (r, by[r["seed"], ("movimiento" if r["arm"] == "limpio" else "ambos"), True])
        for r in rows
        if r["T"] is not None and r["arm"] in ("limpio", "luz")
    ]
    assert len(pairs) == 384
    out = {}
    for k in VERSIONS:
        counts = Counter()
        shifts = []
        for r, m in pairs:
            a = compare(r, k)[0]
            b = compare(m, k)[0]
            counts[
                "both"
                if np.isfinite(a) and np.isfinite(b)
                else "still"
                if np.isfinite(a)
                else "motion"
                if np.isfinite(b)
                else "none"
            ] += 1
            if np.isfinite(a) and np.isfinite(b):
                shifts.append(abs(r[k]["t90"] - m[k]["t90"]))
        out[k] = dict(
            **counts,
            median=float(np.median(shifts)),
            overHalf=sum(t >= 0.5 for t in shifts),
        )
    return out


def interventions(rows):
    controls = {r["key"]: r for r in rows if r["arm"] == "neutra"}
    assert len(controls) == 48
    out = {}
    for arm in ("neutra", "entera", "fraccion", "deforma"):
        group = [r for r in rows if r["arm"] == arm]
        pairs = [
            (controls[r["key"]], r)
            for r in group
            if r["prob"] is not None and controls[r["key"]]["prob"] is not None
        ]
        changes = [abs(r["prob"] - n["prob"]) for n, r in pairs]
        out[arm] = {
            "n": len(pairs),
            "missing": len(group) - len(pairs),
            "changed": sum(x > 0.05 for x in changes),
            "drift": float(np.mean(changes)),
            "highControl": sum(r["T"] is None and r["prob"] > 0.95 for _, r in pairs),
            "highPositive": sum(
                r["T"] is not None and r["prob"] > 0.95 for _, r in pairs
            ),
            "flipped": sum(
                bool(r["310"]) != bool(controls[r["key"]]["310"]) for r in group
            ),
        }
    return out


def failures(history):
    fp = [r for r in history if any(compare(r, k)[1] for k in VERSIONS)]
    extra = [r for r in fp if compare(r, "310")[1] and not compare(r, "244")[1]]
    if "--exportar" in sys.argv:
        folder = ROOT.parents[1] / "build/ciclos252/banco/173/testigo"
        sample = json.loads((folder / "17100118.json").read_text())
        ids = {r["key"] for r in extra}
        fields = (
            "key",
            "seed",
            "case",
            "mode",
            "ceiling",
            "start",
            "glove",
            "fps",
            "paired82",
            "artifactStart82",
            "firstDifference82",
        )
        meta = [{k: r.get(k) for k in fields} for r in sample if r["key"] in ids]
        (ROOT / "Detenciones311.json").write_text(json.dumps(meta, indent=2) + "\n")
    meta = json.loads((ROOT / "Detenciones311.json").read_text())
    assert len(meta) == len(extra) == 2
    assert meta[1]["paired82"] == meta[0]["key"]
    assert all(r["case"] == "parada" and r["ceiling"] > 0.1 for r in meta)
    for m in meta:
        r = next(r for r in extra if r["key"] == m["key"])
        assert m["seed"] == int(r["seed"]) and r["T"] is None
    return [
        {
            "serie": r["serie"],
            "key": r["key"],
            "seed": r["seed"],
            "T": r["T"],
            "times": {k: r[k]["t90"] if r[k] else None for k in VERSIONS},
            "risk": r["prob"],
            "bound": r["bound"],
            "reason": r["via"],
        }
        for r in fp
        + [
            r
            for r in history
            if compare(r, "310")[0] >= 1 and not compare(r, "244")[0] >= 1
        ]
    ]


def check_parity(by):
    rows = {r["key"]: r for k in FRESH for r in by[k]}
    assert len(rows) == 2304
    required = {
        k
        for k, r in rows.items()
        if bool(r["310"]) != bool(r["244"]) or compare(r, "310")[1]
    }
    docs = json.loads((ROOT / "Paridad311.json").read_text())
    seen = {r["key"] for r in docs}
    assert len(seen) == len(docs) and required <= seen <= rows.keys()
    assert all(0 <= r["error"] < 0.001 for r in docs)
    case = json.loads((ROOT / "Frontera311.json").read_text())
    assert len(case) == 4
    for rec in case:
        for k, view in [("key", "quieto"), ("other", "movil")]:
            r = rows[rec[k]]
            assert int(r["seed"]) == rec["seed"] and r["T"] == rec["T"]
            assert (
                max(abs(r[f] - rec[view + "_" + f]) for f in ("prob", "clock", "bound"))
                < 2e-5
            )
    return {
        "checked": len(seen),
        "required": len(required),
        "maxDiff": max(r["error"] for r in docs),
    }


def summary():
    by, history = datasets()
    primary = by["examen"] + by["confirmacion"]
    out = {
        "parity": check_parity(by),
        "under8": {
            k: sum(
                r["T"] is not None and r["T"] >= 8 and bool(r[k]) and r[k]["t90"] < 8
                for r in by["frontera"]
            )
            for k in VERSIONS
        },
        "families": families(primary),
        "tracking": movement(primary),
        "interventions": interventions(by["copias"]),
        "failures": failures(history),
        "copies": {k: pack(by[k]) for k in COPIES},
        "allFresh": pack([r for k in FRESH for r in by[k]]),
        "stopped": pack(
            [r for r in primary if r["T"] is None and 0.1 < r["ceiling"] <= 0.12]
        ),
    }
    (ROOT / "Auditoria311.json").write_text(
        json.dumps(out, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    for k in ["families", "tracking", "interventions"]:
        for p, r in out[k].items():
            print(p, {field: round(v, 4) for field, v in r.items()})
    print("controles cercanos", out["stopped"]["310"]["controls"])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    summary()
