"""Evaluación pareada. Remuestreo estratificado por mano y partición."""

import json
from collections import Counter
from datos464 import HERE
from metricas448 import mark
from metricas460 import compare, interval

PRIOR = ("448", "454", "460", "460R")
METHODS = (
    "376",
    *PRIOR,
    "466",
    "sinCentro",
    "sinReposo",
    "sinRed",
    "sinVeto",
    "sinApertura",
    "sinTiempo",
)


def groups(rows):
    out = {}
    for name, g in [("total", rows)] + [
        (f"crf{c}", [r for r in rows if r["crf"] == c]) for c in (0, 18, 28)
    ]:
        out[name] = g
        for k, a, b in [
            ("rapidos", 0, 6),
            ("lentos", 6, 8),
            ("seis", 6, 7),
            ("siete", 7, 8),
            ("largos", 8, 10),
        ]:
            out[name + "_" + k] = [r for r in g if r["T"] and a <= r["T"] < b]
    for key in ("neighbor", "glove", "tag", "motion", "light", "contrast", "case"):
        for j in sorted({r[key] for r in rows}):
            out[key + str(j)] = [r for r in rows if r[key] == j]
    out["guanteVecino"] = [r for r in rows if r["glove"] and r["neighbor"]]
    for v in (0.85, 0.88, 0.89, 0.895):
        out["techo" + str(v)] = [
            r for r in rows if r["case"] == "detenida" and r["limit"] == v
        ]
    return out


def main(rows):
    assert len(rows) == 432 and len({r["seed"] for r in rows}) == 48
    g = groups(rows)
    report = {k: {m: compare(rr, m, "460") for m in METHODS} for k, rr in g.items()}
    keys = (
        "total",
        "total_lentos",
        "total_siete",
        "crf0_lentos",
        "tagexamen",
        "tagreplica",
    )
    report["safety"] = {m: compare(rows, "466", m) for m in PRIOR}
    report["intervals"] = {k: interval(g[k], "460", "466") for k in keys}
    report["reasons"] = {}
    for k, rr in [
        ("eligible", [r for r in rows if r["T"] and r["T"] < 8]),
        ("controls", [r for r in rows if not r["T"]]),
    ]:
        report["reasons"][k] = dict(Counter(r["reason"] for r in rr))
    incidents = []
    for r in rows:
        before, after = mark(r, r["460"]), mark(r, r["466"])
        if (
            any(before[k] != after[k] for k in ("hit", "point", "wrong", "fp"))
            or any(after[k] for k in ("wrong", "fp"))
            or any(mark(r, r[m])["fp"] for m in PRIOR)
        ):
            inc = {
                k: r[k]
                for k in (
                    "key",
                    "seed",
                    "tag",
                    "case",
                    "T",
                    "limit",
                    "crf",
                    *PRIOR,
                    "466",
                    "reason",
                )
            }
            inc.update(
                antes=before,
                despues=after,
                score=r["center"]["score"],
                end=r["center"]["rest"]["end"],
                ambiguity=r["deep"]["ambiguity"],
                cross=r["deep"]["cross"],
            )
            incidents.append(inc)
    report["incidents"] = incidents

    def improved(k):
        a, b = report[k]["460"], report[k]["466"]
        return (
            b["point"] > a["point"]
            and b["hit"] > a["hit"]
            and b["mae"] is not None
            and a["mae"] is not None
            and b["mae"] < a["mae"]
        )

    report["promote"] = (
        all(improved(k) for k in ("total", "total_lentos"))
        and all(not (z["new_fp"] or z["new_wrong"]) for z in report["safety"].values())
        and all(
            report[k]["466"]["hit"] >= report[k]["460"]["hit"]
            for k in ("tagexamen", "tagreplica")
        )
    )
    (HERE / "Resultados466.json").write_text(
        json.dumps(report, allow_nan=False, indent=2) + "\n"
    )
    for k in keys + ("crf0", "crf18", "crf28"):
        print(
            k,
            [
                (m, a["point"], a["hit"], round(a["mae"] or 0, 3), a["fp"], a["wrong"])
                for m, a in report[k].items()
                if m in (*PRIOR, "466")
            ],
        )
    print("Promover", report["promote"])
    return report


if __name__ == "__main__":
    main(list(map(json.loads, (HERE / "Evaluacion466.jsonl").read_text().splitlines())))
