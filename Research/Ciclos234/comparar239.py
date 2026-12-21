"""Volver a calcular el examen a partir de las decisiones. Solo depende de NumPy."""

import csv, json
from collections import Counter
import numpy as np
from metricas239 import (
    ROOT,
    read,
    compare,
    report,
    strata,
    matched,
    resample,
    KEYS,
)


def group(name):
    return read(ROOT / (name + ".json"))


def series():
    rows = sum((group("N" + k) for k in ("173", "deriva", "estres")), [])
    history = {
        k: group("R" + k) for k in ["185", "203", "209", "215", "221", "227", "233"]
    }
    for k, n in [("215", 256), ("221", 128)]:
        for lab in ("frontera", "fina", "fuerte"):
            a = group("R" + k + lab)
            assert len(a) == n
            history[k + lab] = a
            assert all(
                r["key"] == s["key"] and r["rgbSHA"] == s["rgbSHA"]
                for r, s in zip(a, history[k + "frontera"], strict=True)
            )
    assert len(rows) == 1920 and len({r["seed"] for r in rows}) == 240
    assert sum(r["T"] is not None for r in rows) == 864
    assert [
        len(history[k]) for k in ["185", "203", "209", "215", "221", "227", "233"]
    ] == [192] + [1920] * 6
    history["extra"] = group("Rextra")
    assert len(history["extra"]) == 576
    full = rows + sum(history.values(), [])
    assert len(full) == 15360 and len({r["key"] for r in full}) == 14592
    return rows, history, full


def compact(rows):
    return {k: report(rows, k) for k in KEYS}


def analyse():
    rows, history, full = series()
    parts = strata(rows)
    for name, lo, hi in [("margin0", 0, 2), ("margin2", 2, 5), ("margin5", 5, 10)]:
        parts[name] = [
            r for r in rows if r["T"] is not None and lo <= 9.9 - r["T"] < hi
        ]
    groups = {**parts, **history, "all": full}
    sets = {k: compact(g) for k, g in groups.items()}
    f = sets["total"]["238"]
    added = {
        k: [r["key"] for r in full if compare(r, "238")[1] and not compare(r, k)[1]]
        for k in KEYS[:-1]
    }
    criteria = {"noNew": not any(added.values()), "zeroExam": f["fp"] == 0}
    zero = sets["all"]["238"]["fp"] == 0
    bayes = {}
    paired = {}
    for k in KEYS[:-1]:
        b = sets["total"][k]
        paired[k] = {name: matched(g, k) for name, g in groups.items()}
        tests = dict(
            coverage=f["valid"] > b["valid"],
            hit=f["hit"] > b["hit"],
            precision=f["precision"] >= b["precision"],
            mae=f["mae"] <= b["mae"],
            large=f["large"] <= b["large"],
            rescue=paired[k]["total"]["gained"]["large"] == 0,
            fast=sets["t0"]["238"]["hit"] >= sets["t0"][k]["hit"],
            slow=sets["t2"]["238"]["hit"] >= sets["t2"][k]["hit"],
        )
        criteria.update({k + "_" + label: v for label, v in tests.items()})
        bayes[k] = resample(rows, k)
    fixed = {
        k: {name: report(groups[name], k) for name in ("total", "all", "t0", "t2")}
        for k in ("f25", "f50", "f100")
    }
    for r in full:
        if r["238"] and r["220"]:
            assert all(r["238"][k] == r["220"][k] for k in ("at", "onset"))
    waits = {
        str(h): report([r for r in rows if r.get("horizon") == h], "238")
        for h in [0.25, 0.50, 1.0, None]
    }
    attempts = [r for r in rows if r["T"] is not None and not r["220"] and "tests" in r]
    rescue = Counter(r["route238"] for r in attempts)
    audit = {
        name: report([r for r in rows if r.get("route238") == name], "238")
        for name in ("conservada", "adicional")
    }
    misses = [r for r in rows if r["T"] is not None and not r["238"]]
    err = [abs(r["estimate"] - r["T"]) for r in misses if "estimate" in r]
    return dict(
        sets=sets,
        zero=zero,
        newFalse=added,
        criteria=criteria,
        promote=all(criteria.values()),
        goal=f["coverage"] >= 0.30,
        bayes=bayes,
        paired=paired,
        fixed=fixed,
        waits=waits,
        audit=audit,
        rescue=dict(rescue),
        missing=dict(
            routes=dict(Counter(r["route238"] for r in misses)),
            potential=sum(e < 0.5 for e in err),
            large=sum(e >= 1 for e in err),
        ),
    )


def export():
    rows, _, _ = series()
    with (ROOT / "Tomas.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["id", "mano", "banco", "T90_referencia_s", "decision238", "plazo_local_s"]
            + [v + k for k in KEYS for v in ("T90_", "error_absoluto_", "FP_")]
        )
        for r in rows:
            values = []
            for k in KEYS:
                e, fp = compare(r, k)
                values.extend(
                    [
                        r[k]["t90"] if r[k] else None,
                        e if np.isfinite(e) else None,
                        int(fp),
                    ]
                )
            w.writerow(
                [
                    r["key"],
                    r["seed"],
                    r["bank"],
                    r["T"],
                    r["route238"],
                    r.get("horizon"),
                    *values,
                ]
            )


if __name__ == "__main__":
    result = analyse()
    p = ROOT / "Resultado.json"
    if not p.exists():
        p.write_text(
            json.dumps(result, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
        export()
    saved = read(p)
    for k in result:
        if k != "bayes":
            assert saved[k] == result[k], k
    for k in KEYS[:-1]:
        for key, z in result["bayes"][k].items():
            q = saved["bayes"][k][key]
            if key == "joint":
                assert abs(q - z) < 1e-4
            else:
                for field in z:
                    np.testing.assert_allclose(z[field], q[field], atol=1e-4)
    print(result["criteria"], result["sets"]["total"])
