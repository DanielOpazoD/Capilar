"""Reproducir el examen desde las salidas individuales. No se ajusta ningún umbral."""

import csv, json
from collections import Counter
import numpy as np
from metricas245 import ROOT, read, report, compare, KEYS, resample, strata, matched


def sets():
    data = {p.stem: read(p) for p in sorted((ROOT / "lecturas").glob("*.json"))}
    main = sum([data.pop("E" + k) for k in ("173", "deriva", "estres")], [])
    history = sum(data.values(), [])
    assert (
        len(main) == 1920
        and len({r["seed"] for r in main}) == 240
        and len({r["key"] for r in main}) == 1920
    )
    assert sum(r["T"] is not None for r in main) == 864
    assert len(history) == 15936 and len({r["key"] for r in history}) == 15168
    for col in ("key", "seed"):
        assert {r[col] for r in main}.isdisjoint(r[col] for r in history)
    for r in main + history:
        for k in KEYS:
            if r[k]:
                assert abs(r[k]["at"] - r[k]["onset"] - 9.9) < 1e-4
        assert (not r["acuerdo"]) or r["244"]
    return main, data, history


def brier(rows):
    usable = [r for r in rows if "riesgos" in r]

    def calc(group):
        p = np.array([r["riesgos"][0] for r in group])
        y = np.array([r["T"] is not None for r in group])
        return dict(
            n=len(group),
            mean=float(p.mean()),
            observed=float(y.mean()),
            brier=float(((p - y) ** 2).mean()),
        )

    return dict(
        all=calc(usable),
        bins=[
            calc(a)
            for a in (
                [r for r in usable if lo <= r["riesgos"][0] < hi]
                for lo, hi in zip([0, 0.1, 0.5, 0.9, 0.99], [0.1, 0.5, 0.9, 0.99, 1.01])
            )
            if a
        ],
    )


def analyze():
    main, groups, old = sets()
    allrows = old + main
    banks = {**groups, **strata(main), "old": old, "all": allrows}
    perf = {name: {k: report(v, k) for k in KEYS} for name, v in banks.items()}
    secondary = {k: report(main, k) for k in ("sinAjuste", "verde", "cola")}
    paired = {
        k: {label: matched(banks[label], k) for label in ("total", "old", "all")}
        for k in KEYS[:-1]
    }
    new = {
        k: {
            b: [r["key"] for r in v if compare(r, "244")[1] and not compare(r, k)[1]]
            for b, v in [("total", main), *groups.items()]
        }
        for k in KEYS[:-1]
    }
    tests = dict()
    a, b = (perf["total"][k] for k in ("232", "244"))
    for k in ("232", "acuerdo"):
        tests[k + "_no_new"] = not any(new[k].values())
    tests.update(
        clean=b["fp"] == 0,
        more=b["valid"] > a["valid"],
        more_hits=b["hit"] > a["hit"],
        precision=b["precision"] >= a["precision"],
        mae=b["mae"] <= a["mae"],
        large=b["large"] <= a["large"],
        rescue=paired["232"]["total"]["gained"]["large"] == 0,
        fast=perf["t0"]["244"]["hit"] >= perf["t0"]["232"]["hit"],
        slow=perf["t2"]["244"]["hit"] >= perf["t2"]["232"]["hit"],
    )
    reasons = Counter(r["via"] for r in main if r["T"] is not None and r["244"] is None)
    return dict(
        sets=perf,
        secondary=secondary,
        paired=paired,
        new=new,
        criteria=tests,
        passed=all(tests.values()),
        bayes={k: resample(main, k) for k in ("232", "acuerdo")},
        calibration=brier(main),
        missing=dict(reasons),
    )


def emit():
    main, _, _ = sets()
    keys = ["232", "238", "acuerdo", "244", "sinAjuste", "verde", "cola"]
    with (ROOT / "Tomas.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "identificador",
                "mano_simulada",
                "grupo",
                "T90_simulado_s",
                *keys,
                "FP_244",
                "error_244_s",
                "via",
                "p_cruce",
                "p_meseta",
                "sensibilidad",
                "testigos",
            ]
        )
        for r in main:
            e, fp = compare(r, "244")
            w.writerow(
                [
                    r["key"],
                    r["seed"],
                    r["bank"],
                    r["T"],
                    *[round(r[k]["t90"], 5) if r[k] else None for k in keys],
                    int(fp),
                    round(e, 5) if np.isfinite(e) else None,
                    r["via"],
                    r.get("riesgos", [None] * 4)[0],
                    r.get("riesgos", [None] * 4)[2],
                    r.get("sensibilidad"),
                    r.get("apoyos"),
                ]
            )


if __name__ == "__main__":
    result = analyze()
    p = ROOT / "Resultado.json"
    if not p.exists():
        p.write_text(
            json.dumps(result, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    assert read(p) == result
    emit()
    for name in ("total", "t0", "t2", "all"):
        print(
            name,
            [
                (k, v["valid"], v["hit"], v["fp"], round(v["mae"] or 0, 4))
                for k, v in result["sets"][name].items()
            ],
        )
    print(result["criteria"])
