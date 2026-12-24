"""Descomponer cambios de cronometraje y auditar las alertas físicas sin cambiar el lector."""

from collections import Counter
import json
from hashlib import sha256
from evaluar496 import ARCHIVE
from lector496 import verify
from metricas496 import TAGS, mark, compare
from rutas496 import HERE


def alert(r):
    # Investigación posterior al examen y la réplica. Se estudia el coste de cada alerta.
    a, b = r["stability"].get("end"), r["local"].get("end")
    if a is None or b is None:
        return None
    if min(a, b) > 0.1 and r["windows"]["candidate"] is None:
        return "déficit en ambas referencias sin cruce local"
    if (r["opt"] or 0) >= 0.5 and min(a, b) < 0 < max(a, b) and abs(a - b) > 0.05:
        return "compresión y desacuerdo de signo"
    return None


def review(rows):
    changes = []
    causes = Counter()
    for r in rows:
        m = mark(r, r["496"])
        flag = alert(r) if r["496"] else None
        if flag:
            causes.update([flag])
        if m["fp"] or flag:
            changes.append(
                {
                    k: r[k]
                    for k in (
                        "key",
                        "seed",
                        "tag",
                        "crf",
                        "case",
                        "T",
                        "limit",
                        "496",
                        "reason",
                        "opt",
                        "glove",
                        "motion",
                        "neighbor",
                        "contrast",
                    )
                }
                | dict(
                    offset=r["origin"] - r["start"],
                    local=r["local"].get("end"),
                    regions=r["stability"].get("end"),
                    window=r["windows"]["reason"],
                    tissue=r["tissue"]["reason"],
                    flag=flag,
                    fp=m["fp"],
                    useful=m["useful"],
                    wrong=m["wrong"],
                )
            )
    return dict(
        total=len(rows),
        meanings=dict(causes),
        examples=changes,
        fp=sum(x["fp"] for x in changes),
        flaggedFP=sum(x["fp"] for x in changes if x["flag"]),
        flaggedUseful=sum(x["useful"] for x in changes if x["flag"]),
        flaggedWrong=sum(x["wrong"] for x in changes if x["flag"]),
    )


def timings(rows):
    both = [r for r in rows if mark(r, r["489T"])["point"]]
    return {
        k: compare(group, "496T", "489T")
        for k, group in (
            ("todas", both),
            ("inferior", [r for r in both if r["489T"]["t"] < 6.5]),
            ("superior", [r for r in both if r["489T"]["t"] >= 6.5]),
        )
    }


def audit(rows):
    verify(archive=True)
    assert (
        sha256((HERE / "casos496.py").read_bytes()).hexdigest()
        == (HERE / "SelloCasos496.sha256").read_text().split()[0]
    )
    return {
        k: dict(alerts=review(group), timing=timings(group))
        for k, group in [
            ("total", rows),
            ("exploracion", [r for r in rows if r["tag"] != "extra"]),
            *((t, [r for r in rows if r["tag"] == t]) for t in TAGS),
        ]
    }


if __name__ == "__main__":
    data = audit(list(map(json.loads, ARCHIVE.read_text().splitlines())))
    for k, part in data.items():
        print(k, {a: v for a, v in part["alerts"].items() if a != "examples"})
    (HERE / "Casos496.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
