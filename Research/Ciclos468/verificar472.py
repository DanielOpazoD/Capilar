"""Auditar los dos grupos posteriores al diseño de 472R sin recalibración."""

import csv
import json
import sys
from hashlib import sha256
from contraste472 import variants, report
from datos470 import HERE
from metricas472 import PRIOR, groups, mark, interval
from politica472 import reader


def load(file):
    return list(map(json.loads, (HERE / file).read_text().splitlines()))


def score():
    from evaluar442 import worker_init
    from confirmacion472 import banco472, TAG
    from combinar471 import run
    from lector472 import verify

    worker_init()
    verify()
    banco472.verify_identity()
    rows = run(TAG)
    assert len(rows) == 216
    for r in rows:
        r["472"], r["reason"] = reader(r)
    (HERE / "Confirmacion472.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in variants(rows))
    )


def audit(rows):
    d = report(rows)
    for k in ("total", "total_lentos", "total_siete"):
        g = groups(rows)[k]
        # El código histórico remuestrea dos particiones con estos nombres.
        paired = [
            dict(r, tag="examen" if r["tag"] == "extra" else "replica") for r in g
        ]
        d[k]["intervalo"] = interval(paired, "466S", "472R")
    d["changes"] = []
    for r in rows:
        a, b = mark(r, r["466S"]), mark(r, r["472R"])
        if a["fp"] or b["fp"] or any(a[k] != b[k] for k in ("hit", "point", "wrong")):
            d["changes"].append(dict(key=r["key"], before=a, after=b, why=r["reasonR"]))
    return d


def comparison(rows):
    def display(out):
        if out is None:
            return ""
        return ">=8" if out["side"] == 1 else round(out["t"], 6)

    with (HERE / "Comparacion472.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        cols = [
            "tag",
            "seed",
            "key",
            "crf",
            "glove",
            "neighbor",
            "motion",
            "case",
            "limit",
            "T",
        ]
        variants = (*PRIOR, "472", "472T", "472R")
        w.writerow(
            cols
            + [a + k for k in variants for a in ["T", "FP", "Lado", "Acierto", "Error"]]
            + ["motivo472", "motivo472R"]
        )
        for r in rows:
            line = [r[k] for k in cols]
            for k in variants:
                v = mark(r, r[k])
                line.extend(
                    [display(r[k]), v["fp"], v["wrong"], v["hit"], v.get("error", "")]
                )
            w.writerow(line + [r["reason"], r["reasonR"]])


def main():
    for line in (HERE / "SelloRevision472.sha256").read_text().splitlines():
        digest, file = line.split()
        assert sha256((HERE / file).read_bytes()).hexdigest() == digest
    if "--medir" in sys.argv:
        score()
    primary = variants(load("Evaluacion472.jsonl"))
    extra = load("Extra472.jsonl")
    final = load("Confirmacion472.jsonl")
    prospective = extra + final
    allrows = primary + prospective
    assert len(allrows) == 792 and len({r["seed"] for r in allrows}) == 88
    history = json.loads((HERE / "nube/matrices.json").read_text())["seeds"]
    assert not set(sum(history.values(), [])) & {r["seed"] for r in allrows}
    seen = {}
    for r in allrows:
        assert reader(r) == (r["472"], r["reason"])
        assert reader(r, expand=False)[0] == r["472T"]
        from revision472 import revised

        keys = "valid origin surface regional deep spatial 466S opt gapEnd gpu center".split()
        assert revised({k: r[k] for k in keys}) == (r["472R"], r["reasonR"])
        assert seen.setdefault(r["sha"], r["472R"]) == r["472R"]
    comparison(allrows)
    results = {
        "final": audit(final),
        "prospective": audit(prospective),
        "all": report(allrows),
    }

    def ok(g):
        for k in ("total", "total_lentos"):
            a, b = g[k]["472R"], g[k]
            for ref in ["466S", "460"]:
                c = b[ref]
                if (
                    a["point"] <= c["point"]
                    or a["hit"] <= c["hit"]
                    or a["mae"] >= c["mae"]
                ):
                    return False
        return all(not (v["new_fp"] or v["new_wrong"]) for v in g["safetyR"].values())

    g = results["prospective"]
    results["promoteR"] = ok(g) and all(
        g[k]["472R"]["hit"] >= g[k]["466S"]["hit"]
        for k in ["tagextra", "tagconfirmacion"]
    )
    (HERE / "Verificacion472.json").write_text(
        json.dumps(results, allow_nan=False, indent=2) + "\n"
    )
    for name in ("final", "prospective", "all"):
        h = results[name]
        for k in ("total", "total_lentos", "total_siete"):
            print(
                name,
                k,
                [
                    (
                        m,
                        v["point"],
                        v["hit"],
                        round(v["mae"] or 0, 3),
                        v["fp"],
                        v["wrong"],
                    )
                    for m, v in h[k].items()
                    if m in ("460", "466S", "472R")
                ],
            )
        print(
            "nuevos FP y lado",
            [(m, v["new_fp"], v["new_wrong"]) for m, v in h["safetyR"].items()],
        )
    print("Promover", results["promoteR"])


if __name__ == "__main__":
    main()
