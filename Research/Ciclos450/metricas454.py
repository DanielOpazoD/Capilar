"""Una mano por unidad de remuestreo, incluidas todas sus repeticiones."""

from collections import defaultdict
import json
import numpy as np
from datos452 import HERE
from metricas448 import summary, bootstrap, mark

METHODS = ("376", "448", "soloTiempo", "sinVeto", "sinAmpliar", "454")


def metrics(rr, method):
    return summary([dict(r, **{"442": r["448"]}) for r in rr], method)


def interval(rr):
    return bootstrap([dict(r, **{"442": r["448"], "448": r["454"]}) for r in rr])


def compare(rows, method):
    paired = defaultdict(dict)
    for r in rows:
        paired[r["pair"]][r["crf"]] = r
    assert len(paired) == 144 and all(set(s) == {0, 18, 28} for s in paired.values())
    report = {}
    for src, dst in [(28, 18), (28, 0), (18, 0)]:
        sub = [
            dict(s[dst], **{"448": s[src][method], "454": s[dst][method]})
            for s in paired.values()
        ]
        slow = [r for r in sub if 6 <= (r["T"] or 0) < 8]
        report[f"{src}-{dst}"] = dict(
            all=metrics(sub, "454"),
            slow=metrics(slow, "454"),
            delta=interval(sub),
            deltaSlow=interval(slow),
        )
    return report


def nets(rows):
    rows = [r for r in rows if r["valid"]]
    target = np.array([bool(r["T"]) for r in rows])
    stats = {}
    for key in ["global", "experts", "paired", "contrast", "cross", "448"]:
        y = np.array(
            [r["net"]["cross"] if key == "448" else r["new"][key] for r in rows]
        )
        diff = y[target, None] - y[~target][None, :]
        stats[key] = dict(
            n=len(y),
            brier=float(np.mean((target - y) ** 2)),
            auc=float(np.mean((diff > 0) + 0.5 * (diff == 0))),
        )
    return stats


def main(rows):
    groups = {"total": rows}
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
    report = {k: {m: metrics(rr, m) for m in METHODS} for k, rr in groups.items()}
    important = [
        "total",
        "total_lentos",
        "crf0",
        "crf0_lentos",
        "crf18",
        "crf18_lentos",
        "crf28",
        "crf28_lentos",
    ]
    report["networks"] = {
        k: nets(groups[k]) for k in ["total", "crf0", "crf18", "crf28"]
    }
    report["intervals"] = {k: interval(groups[k]) for k in important}
    report["source"] = {m: compare(rows, m) for m in ["448", "454"]}

    def win(k):
        a, b = report[k]["448"], report[k]["454"]
        return (
            b["point"] > a["point"]
            and b["hit"] > a["hit"]
            and a["mae"] is not None
            and b["mae"] < a["mae"]
            and not (b["new_fp"] or b["new_wrong"])
        )

    report["promote"] = all(win(k) for k in ("total", "total_lentos", "crf0_lentos"))
    (HERE / "Resultados454.json").write_text(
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
                if m in ("376", "448", "454")
            ],
        )
    return report


if __name__ == "__main__":
    main(
        [
            json.loads(line)
            for line in (HERE / "Evaluacion454.jsonl").read_text().splitlines()
        ]
    )
