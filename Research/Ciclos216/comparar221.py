"""Recuento independiente de PyTorch a partir de las decisiones por archivo."""

from metricas221 import (
    ROOT,
    read,
    compare,
    report,
    scores,
    strata,
    matched,
    resample,
    KEYS,
)
from collections import Counter
import numpy as np
import json

NATIVE = ["frontera", "fina", "fuerte"]
HISTORY = ["185", "203", "209", "215"] + ["215" + k for k in NATIVE]


def group(k):
    return read(ROOT / (k + ".json"))


def compact(g):
    return {k: report(g, k) for k in KEYS}


def series():
    rows = sum((group("N" + k) for k in ("173", "deriva", "estres")), [])
    panels = {k: group("N" + k) for k in NATIVE}
    historical = {k: group("R" + k) for k in HISTORY}
    assert len(rows) == 1920 and len({r["seed"] for r in rows}) == 240
    assert sum(r["T"] is not None for r in rows) == 864
    assert list(map(len, historical.values())) == [192, 1920, 1920, 1920, 256, 256, 256]
    main = rows + panels["frontera"] + sum((historical[k] for k in HISTORY[:5]), [])
    assert len(set(r["key"] for r in main)) == len(main) == 8256
    return rows, panels, historical


def paired(a, b):
    assert len(a) == len(b) == 128
    diffs = []
    n = 0
    loss = 0
    gain = 0
    for x, y in zip(a, b, strict=True):
        assert x["key"] == y["key"] and x["rgbSHA"] == y["rgbSHA"]
        if x["sha"] == y["sha"]:
            n += 1
            assert bool(x["220"]) == bool(y["220"])
            if x["220"]:
                assert abs(x["220"]["t90"] - y["220"]["t90"]) < 0.001
        if x["T"] is None:
            continue
        if x["220"] and y["220"]:
            diffs.append(abs(x["220"]["t90"] - y["220"]["t90"]))
        elif x["220"]:
            loss += 1
        elif y["220"]:
            gain += 1
    return dict(
        common=len(diffs),
        mean=float(np.mean(diffs)) if diffs else None,
        max=max(diffs, default=None),
        changed=sum(d >= 0.5 for d in diffs),
        loss=loss,
        gain=gain,
        identicalBytes=n,
    )


def progressive(g):
    res = {k: report(g, k) for k in ("211", "219")}
    res["profile"] = sum(r["n"] > 0 for r in g)
    res["prefixTests"] = sum(len(r["checks"]) for r in g)
    res["negative"] = [sum(bool(r.get("ref" + str(i))) for r in g) for i in range(2)]
    for k in ("211", "219"):
        use = [r[k]["at"] - r[k]["onset"] for r in g if np.isfinite(compare(r, k)[0])]
        res[k]["avg"] = float(np.mean(use)) if use else None
        res[k]["by"] = [sum(u <= v for u in use) for v in (3, 5, 7, 8, 9, 10)]
    return res


def analyse():
    rows, p, h = series()
    z = group("Prefijos")
    assert len(z) == 768 and {r["key"] for r in z[640:]} == {
        r["key"] for r in p["frontera"]
    }
    assert {r["key"] for r in z[:640]} <= {r["key"] for r in rows} and len(
        {r["seed"] for r in z[:640]}
    ) == 80
    groups = strata(rows)
    for name, lo, hi in [("margin0", 0, 2), ("margin2", 2, 5), ("margin5", 5, 10)]:
        groups[name] = [
            r for r in rows if r["T"] is not None and lo <= 9.9 - r["T"] < hi
        ]
    groups.update(p)
    groups.update(h)
    sets = {k: compact(g) for k, g in groups.items()}
    b = sets["total"]["214"]
    f = sets["total"]["220"]
    matched214 = matched(rows, "214")
    criteria = dict(
        zero=not any(v["220"]["fp"] for v in sets.values()),
        coverage=f["valid"] > b["valid"],
        hit=f["hit"] > b["hit"],
        precision=f["precision"] >= b["precision"],
        mae=f["mae"] <= b["mae"],
        large=f["large"] <= b["large"],
        rescue=matched214["gained"]["large"] == 0,
        fast=sets["t0"]["220"]["hit"] >= sets["t0"]["214"]["hit"],
        slow=sets["t2"]["220"]["hit"] >= sets["t2"]["214"]["hit"],
    )
    arms = {}
    for k in ["total", "t0", "t2", "fina", "frontera", "fuerte"]:
        arms[k] = {
            v: scores(groups[k], i)
            for i, v in enumerate(
                ["base", "ranking", "augmentation", "both", "average"]
            )
        }
    misses = [r for r in rows if r["T"] is not None and not r["220"]]
    proposals = [abs(r["proposal"] - r["T"]) for r in misses if "proposal" in r]
    seq = {
        k: progressive(v)
        for k, v in [("main", z[:640]), ("boundary", z[640:]), ("total", z)]
    }
    return dict(
        sets=sets,
        criteria=criteria,
        promote=all(criteria.values()),
        goal=f["coverage"] >= 0.30,
        missing=dict(
            routes=dict(Counter(r["route220"] for r in misses)),
            hit=sum(v < 0.5 for v in proposals),
            large=sum(v >= 1 for v in proposals),
        ),
        matched=matched214,
        paired={k: matched(g, "214") for k, g in groups.items()},
        bayes=resample(rows, "214"),
        arms=arms,
        progressive=seq,
        codec={
            i + "_" + j: paired(p[i], p[j])
            for i, j in [
                ("fina", "frontera"),
                ("frontera", "fuerte"),
                ("fina", "fuerte"),
            ]
        },
    )


if __name__ == "__main__":
    result = analyse()
    path = ROOT / "Resultado.json"
    if not path.exists():
        path.write_text(
            json.dumps(result, indent=1, allow_nan=False, ensure_ascii=False) + "\n"
        )
    assert read(path) == result
    print("Criterios", result["criteria"])
    print(result["sets"]["total"]["220"])
