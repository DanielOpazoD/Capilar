"""Análisis estratificado y pareado reproducible con los dos CSV y NumPy."""

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
MODELS = ("244", "244+", "310", "316", "334", "334R", "8s")
DELTA = 0.23244171675586722
BANDS = ("0–3", "3–6", "6–7,5", "7,5–8", "8–10")


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def num(s):
    return float(s) if s != "" else None


def tick(r, m):
    if m == "8s":
        # Comparador que espera al archivo completo y siempre responde ocho.
        return 8.0, float(r["start"]) + 10, 1, None, None
    k = "244" if m == "244+" else m
    t, at, lo, hi = [num(r[k + "_" + q]) for q in ("t90", "at", "lo", "hi")]
    if t is None:
        return None
    if m == "244+" and t >= 6.2:
        t += DELTA
    side = int(r["side" + m]) if m in ("334", "334R") else (1 if t >= 8 else -1)
    assert side in (-1, 0, 1) and (not side or (t >= 8) == (side > 0))
    if m in ("334", "334R"):
        assert lo <= t <= hi and (side or lo <= 8 <= hi)
    return t, at, side, lo, hi


def classify(r, m):
    return score(r, tick(r, m), m in ("334", "334R"))


def score(r, v, interval=False):
    truth = num(r["T"])
    z = {
        "active": int(truth is not None),
        "slow": int(truth is not None and truth >= 8),
    }
    if v is None:
        return z
    t, at, side, lo, hi = v
    if truth is None or at + 1e-7 < float(r["start"]) + truth:
        return dict(
            z, false=1, early=int(truth is not None), controlFP=int(truth is None)
        )
    err = abs(t - truth)
    right = bool(side) and (side > 0) == (truth >= 8)
    z.update(
        valid=1,
        abs=err,
        bias=t - truth,
        hit=int(err < 0.5),
        large=int(err >= 1),
        uncertain=int(not side),
        correct=int(right),
        under=int(side < 0 and truth >= 8),
        over=int(side > 0 and truth < 8),
        joint=int(right and err < 0.5),
        fastOutput=int(side < 0),
        slowSide=int(side > 0 and truth >= 8),
    )
    if interval:
        z.update(covered=int(lo <= truth <= hi), width=hi - lo)
    return z


def summarize(rows, m):
    ctr = Counter()
    fp = set()
    big = set()
    for r in rows:
        z = r["stats"][m]
        ctr.update(z)
        if z.get("false"):
            fp.add(r["key"])
        if z.get("large"):
            big.add(r["key"])
    prev = {r["key"] for r in rows if r["stats"]["244"].get("false")}
    old = {r["key"] for r in rows if r["stats"]["244"].get("large")}
    n = ctr["active"]
    v = ctr["valid"]
    data = {
        k: ctr[k]
        for k in [
            "active",
            "slow",
            "valid",
            "hit",
            "joint",
            "correct",
            "large",
            "under",
            "over",
            "uncertain",
            "fastOutput",
            "slowSide",
            "false",
            "controlFP",
            "early",
        ]
    }
    data.update(
        controls=len(rows) - n,
        mae=ctr["abs"] / v if v else None,
        bias=ctr["bias"] / v if v else None,
        newFP=len(fp - prev),
        removedFP=len(prev - fp),
        newLarge=len(big - old),
        removedLarge=len(old - big),
        yieldPct=100 * ctr["joint"] / n if n else None,
    )
    if m in ("334", "334R"):
        data.update(covered=ctr["covered"], width=ctr["width"] / v if v else None)
    return data


def screen(rows):
    used = [r for r in rows if r["screen"]]
    info = {}
    for k, active in [("active", True), ("control", False)]:
        z = [r for r in used if bool(r["T"]) == active]
        bins = Counter(r["screen"] for r in z)
        intervals = [r for r in z if r["screen"] == "intervalo"]
        points = [r for r in z if r["screen"] == "cifra"]
        info[k] = {
            "n": len(z),
            "counts": dict(bins),
            "point": len(points),
            "interval": len(intervals),
            "numeric": len(points) + len(intervals),
            "width": float(
                np.mean([float(r["app_hi"]) - float(r["app_lo"]) for r in intervals])
            )
            if intervals
            else None,
        }
        if active:
            info[k].update(
                covered=sum(
                    float(r["app_lo"]) <= float(r["T"]) <= float(r["app_hi"])
                    for r in intervals
                ),
                hit=sum(
                    abs(float(r["app_estimate"]) - float(r["T"])) < 0.5 for r in points
                ),
            )
    return info


def paired(rows):
    # Diferencias en puntos porcentuales. El mismo índice se utiliza en todas las ramas.
    groups = []
    for b in range(5):
        x = sorted(
            (r for r in rows if r["T"] and int(r["band"]) == b), key=lambda r: r["seed"]
        )
        assert len(x) == len({r["seed"] for r in x}) == 10
        groups.append(
            [
                r["stats"]["334R"].get("joint", 0) - r["stats"]["244"].get("joint", 0)
                for r in x
            ]
        )
    d = np.asarray(groups)
    ix = np.random.default_rng(340).integers(10, size=(10000, 5, 10))
    y = d[np.arange(5)[None, :, None], ix].sum((1, 2)) * 2
    return {
        "gain": int((d > 0).sum()),
        "loss": int((d < 0).sum()),
        "pp": int(d.sum() * 2),
        "interval": np.percentile(y, [2.5, 97.5]).tolist(),
    }


def stability(rows, fa, a, b):
    def indexed(k):
        return {
            r["seed"]: r
            for r in rows
            if r["family"] == fa
            and r["camera"] == k
            and r["T"]
            and r["contrast"] == "1.0"
        }

    left, right = indexed(a), indexed(b)
    assert left.keys() == right.keys() and len(left) == 50
    c = Counter()
    for key, x in left.items():
        y = right[key]
        z, w = [r["stats"]["334R"] for r in (x, y)]
        l, r = bool(z.get("valid")), bool(w.get("valid"))
        if l and r:
            t, u = tick(x, "334R"), tick(y, "334R")
            c["both"] += 1
            c["stable"] += int(abs(t[0] - u[0]) <= 0.5)
            c["sameSide"] += int(t[2] == u[2] and t[2] != 0)
        else:
            c["onlyA" if l else "onlyB" if r else "neither"] += 1
        c["lostJoint"] += int(bool(z.get("joint")) and not w.get("joint"))
        c["wonJoint"] += int(bool(w.get("joint")) and not z.get("joint"))
    return dict(
        a=a,
        b=b,
        **{
            k: c[k]
            for k in (
                "both",
                "stable",
                "sameSide",
                "onlyA",
                "onlyB",
                "neither",
                "wonJoint",
                "lostJoint",
            )
        },
    )


def physical(pairs):
    diff = [float(p["opticalT"]) - float(p["T"]) for p in pairs if p["opticalT"]]
    red = [float(p["red"]) for p in pairs if p["red"]]
    exact = sum(not p["first"] for p in pairs)
    return dict(
        pairs=len(pairs),
        lostOptical=len(pairs) - len(diff),
        opticalBias=float(np.mean(diff)) if diff else None,
        misaligned=sum(abs(v) >= 0.5 for v in diff),
        opticalStops=sum(bool(p["opticalStop"]) for p in pairs),
        identical=exact,
        firstByT=sum(
            bool(p["first"]) and float(p["first"]) <= float(p["T"]) for p in pairs
        ),
        outOfView=sum(int(p["outOfView"]) > 0 for p in pairs),
        red=float(np.mean(red)) if red else None,
        redBefore=float(np.mean([float(p["redBefore"]) for p in pairs])),
        **{
            k: sum(bool(p[k]) and float(p[k]) <= 9.9 for p in pairs)
            for k in ("half", "one", "two")
        },
        byT=sum(bool(p["one"]) and float(p["one"]) <= float(p["T"]) for p in pairs),
    )


def summarize_group(rows, pairs):
    data = {m: summarize(rows, m) for m in MODELS}
    data["screen"] = screen(rows)
    data["tracking"] = {
        "registered": sum(r["registered"] == "True" for r in rows if r["T"]),
        "geometry": sum(r["geom"] == "True" for r in rows if r["T"]),
        "routes": dict(Counter(r["route"] for r in rows if r["T"])),
    }
    if pairs:
        assert len(pairs) == sum(bool(r["T"]) for r in rows)
        data["physics"] = physical(pairs)
        data["bands"] = [
            {m: summarize([r for r in rows if r["band"] == str(i)], m) for m in MODELS}
            for i in range(5)
        ]
        if len(pairs) == 50:
            data["delta"] = paired(rows)
    return data


def main():
    rows = read("Tomas340.csv")
    pairs = read("Gemelos338.csv")
    # Auditoría de la referencia. La decisión del lector no recibe ninguna de estas columnas.
    all_pixels = read("Optica338.csv")
    assert len(all_pixels) == 400
    lookup = {
        (s["seed"], s["family"], s["contrast"], bool(s["T"])): s for s in all_pixels
    }
    assert len(lookup) == 400
    for p in pairs:
        k = p["seed"], p["family"], p["contrast"]
        active, stop = lookup[(*k, True)], lookup[(*k, False)]
        assert active["T"] == p["T"] and stop["limit"] == p["limit"]
        assert (
            active["opticalT"] == p["opticalT"] and stop["opticalT"] == p["opticalStop"]
        )
        p.update(opticalT=active["idealFull"], opticalStop=stop["idealFull"])
    assert len(rows) == len({r["key"] for r in rows}) == 850
    assert len({r["seed"] for r in rows}) == 50
    assert len(pairs) == 400
    assert {r["key"] for r in rows if r["T"]} == {r["key"] for r in pairs}
    assert {r["key"] for r in rows if not r["T"] and r["family"] != "nula"} == {
        r["control"] for r in pairs
    }
    for r in rows:
        r["stats"] = {m: classify(r, m) for m in MODELS}
    groups = {}

    def add(name, data):
        keys = {r["key"] for r in data}
        groups[name] = summarize_group(data, [p for p in pairs if p["key"] in keys])

    for f in ("origen", "hill"):
        for k in ("perfil", "amplificada", "anterior", "movimiento", "altas", "rgb"):
            sub = [
                r
                for r in rows
                if r["family"] == f
                and r["camera"] == ("perfil" if k == "amplificada" else k)
                and float(r["contrast"]) == (3.25 if k == "amplificada" else 1)
            ]
            if sub:
                add(f + "_" + k, sub)
    main = [r for r in rows if r["camera"] == "perfil" and float(r["contrast"]) == 1]
    add("principal", main)
    add("amplificada", [r for r in rows if float(r["contrast"]) > 1])
    add("nula", [r for r in rows if r["family"] == "nula"])
    add("total", rows)
    assert (
        groups["principal"]["334R"]["active"] == 100
        and groups["principal"]["334R"]["controls"] == 150
    )
    sensitivity = []
    for cost in (1, 5, 20):

        def utility(s, cost=cost):
            return s["joint"] - cost * (
                s["false"] + s["under"] + s["over"] + s["large"]
            )

        sensitivity.append(
            dict(penalty=cost, **{m: utility(groups["principal"][m]) for m in MODELS})
        )
    diffs = [
        groups[k]["delta"]["pp"]
        for k in (
            "origen_perfil",
            "hill_perfil",
            "origen_amplificada",
            "hill_amplificada",
        )
    ]
    report = {
        "auditDifference": sum(
            bool(r["opticalT"]) != bool(r["idealFull"]) for r in all_pixels
        ),
        "jointFrom6": {
            name: sum(
                bool(r["stats"][name].get("joint"))
                for r in main
                if float(r["T"] or 0) >= 6
            )
            for name in MODELS
        },
        "groups": groups,
        "models": MODELS,
        "bands": BANDS,
        "sensitivity": sensitivity,
        "gate": min(diffs[:2]) >= 3 and min(diffs[2:]) >= -2 and sum(diffs) > 0,
        "stability": [
            stability(rows, *spec)
            for spec in [
                ("origen", "anterior", "movimiento"),
                ("origen", "movimiento", "perfil"),
                ("origen", "perfil", "altas"),
                ("hill", "rgb", "perfil"),
            ]
        ],
    }
    alarms = [
        {
            "key": r["key"],
            "family": r["family"],
            "camera": r["camera"],
            "T": num(r["T"]),
            "limit": num(r["limit"]),
            "contrast": float(r["contrast"]),
            "route": r["route"],
            "previous": bool(r["stats"]["244"].get("false")),
            "current": bool(r["stats"]["334R"].get("false")),
            "screen": r["screen"],
        }
        for r in rows
        if r["stats"]["244"].get("false")
        or r["stats"]["334R"].get("false")
        or (not r["T"] and r["screen"] in ("cifra", "intervalo"))
    ]
    report["alarms"] = alarms
    (ROOT / "Resultados340.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    return report


if __name__ == "__main__":
    main()
