"""Comparaciones por archivo con remuestreo estratificado de manos completas."""

import json
import numpy as np
from datos458 import HERE
from metricas448 import summary, bootstrap, mark

METHODS = (
    "376",
    "448",
    "454",
    "soloTiempo",
    "soloAmpliacion",
    "sinPerdida",
    "sinRegistro",
    "460",
)


def compare(rows, method, ref="448"):
    return summary([dict(r, **{"442": r[ref]}) for r in rows], method)


def interval(rows, ref="448", method="460"):
    return bootstrap([dict(r, **{"442": r[ref], "448": r[method]}) for r in rows])


def nets(rows):
    rows = [r for r in rows if r["valid"]]
    y = np.array([bool(r["T"]) for r in rows])
    stats = {}
    for key in ("base", "signal", "stopPair", "joint", "cross", "448", "452", "shape"):

        def which(r):
            if key == "448":
                return r["net"]["cross"]
            if key == "452":
                return r["new"]["cross"]
            if key == "shape":
                return r["shape"]["event"]
            return r["gpu"][key]

        z = np.array([which(r) for r in rows])
        diff = z[y, None] - z[~y][None, :]
        stats[key] = dict(
            n=len(z),
            auc=float(np.mean((diff > 0) + 0.5 * (diff == 0))),
            brier=float(np.mean((z - y) ** 2)),
        )
    return stats


def main(rows):
    groups = {}
    for name, rr in [("total", rows)] + [
        (f"crf{c}", [r for r in rows if r["crf"] == c]) for c in (0, 18, 28)
    ]:
        groups[name] = rr
        for k, a, b in [
            ("rapidos", 0, 6),
            ("lentos", 6, 8),
            ("seis", 6, 7),
            ("siete", 7, 8),
            ("largos", 8, 10),
        ]:
            groups[name + "_" + k] = [r for r in rr if r["T"] and a <= r["T"] < b]
    for key in ("neighbor", "glove", "tag", "motion", "light", "contrast", "case"):
        for j in sorted({r[key] for r in rows}):
            groups[key + str(j)] = [r for r in rows if r[key] == j]
    report = {k: {m: compare(rr, m) for m in METHODS} for k, rr in groups.items()}
    important = [
        "total",
        "total_lentos",
        "crf0",
        "crf0_lentos",
        "crf18",
        "crf18_lentos",
        "crf28",
        "crf28_lentos",
        "total_siete",
        "tagexamen",
        "tagreplica",
    ]
    report["networks"] = {
        k: nets(groups[k]) for k in ["total", "crf0", "crf18", "crf28"]
    }
    report["intervals"] = {k: interval(groups[k]) for k in important}
    report["versus454"] = {k: compare(groups[k], "460", "454") for k in important}
    report["incidents"] = []
    for r in rows:
        before, after = [mark(r, r[k]) for k in ("448", "460")]
        if any(before[k] or after[k] for k in ("wrong", "fp")) or any(
            before[k] != after[k] for k in ("point", "hit")
        ):
            report["incidents"].append(
                {
                    k: r[k]
                    for k in [
                        "key",
                        "seed",
                        "tag",
                        "case",
                        "limit",
                        "T",
                        "crf",
                        "448",
                        "454",
                        "460",
                        "reason",
                    ]
                }
                | dict(before=before, after=after)
            )

    def win(k):
        a, b = report[k]["448"], report[k]["460"]
        return (
            b["point"] > a["point"]
            and b["hit"] > a["hit"]
            and a["mae"] is not None
            and b["mae"] < a["mae"]
        )

    report["promote"] = all(
        win(k) for k in ("total", "total_lentos", "crf0_lentos")
    ) and all(
        not (q["new_fp"] or q["new_wrong"])
        for q in [report["total"]["460"], report["versus454"]["total"]]
    )
    (HERE / "Resultados460.json").write_text(
        json.dumps(report, allow_nan=False, indent=2) + "\n"
    )
    for k in important:
        print(
            k,
            [
                (
                    m,
                    a["point"],
                    a["hit"],
                    round(a["mae"] or 0, 3),
                    a["wrong"],
                    a["fp"],
                    a["new_fp"],
                    a["new_wrong"],
                )
                for m, a in report[k].items()
                if m in ("448", "454", "460")
            ],
        )
    return report


if __name__ == "__main__":
    main(
        [json.loads(v) for v in (HERE / "Evaluacion460.jsonl").read_text().splitlines()]
    )
