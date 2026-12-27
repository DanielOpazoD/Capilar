"""Fijar la referencia de laboratorio y contar todas las cifras, también las mal clasificadas."""

from hashlib import sha256
from statistics import mean
import json
from evaluar496 import ARCHIVE, METHODS
from lector496 import verify
from metricas496 import mark, compare, criteria, band, TAGS
from rutas496 import HERE


def quantitative(rows, name):
    numeric = [r for r in rows if r[name] and r[name]["side"] == -1]
    timed = [r for r in numeric if r["T"]]
    classes = [r for r in rows if r[name] and r[name]["side"] == 1]
    paired = [r for r in timed if r["489T"] and r["489T"]["side"] == -1]

    def errors(group, key):
        if not group:
            return None
        return mean(abs(r["T"] - r[key]["t"]) for r in group)

    return dict(
        allNumbers=len(numeric),
        numericControls=len(numeric) - len(timed),
        realNumbers=len(timed),
        numericLate=sum(r["T"] >= 8 for r in timed),
        maeAllActual=errors(timed, name),
        withinHalf=sum(abs(r["T"] - r[name]["t"]) < 0.5 - 1e-9 for r in timed),
        strictNumbers=sum(mark(r, r[name])["hit"] for r in numeric),
        pairedWith489T=len(paired),
        pairedMAE=[errors(paired, k) for k in ("489T", name)],
        claims=len(classes),
        claimsCorrect=sum(mark(r, r[name])["correctLong"] for r in classes),
    )


def reference(rows):
    verify(archive=True)
    results = json.loads((HERE / "Resultados496.json").read_text())["conjunto"]
    for k in METHODS:
        assert compare(rows, k) == results["groups"]["total"][k]
    assert criteria(results) == results["criteria"]
    chosen = "496" if results["criteria"]["promote"] else "478R"
    report = {
        label: {m: quantitative(g, m) for m in METHODS}
        for label, g in [
            ("total", rows),
            ("banda", [r for r in rows if band(r)]),
            *((tag, [r for r in rows if r["tag"] == tag]) for tag in TAGS),
        ]
    }
    for k, a in report["total"].items():
        v = results["groups"]["total"][k]
        assert a["strictNumbers"] + a["claimsCorrect"] == v["useful"]
        assert a["claims"] + a["allNumbers"] == v["anyPositive"] + v["controlFP"]
    proof = {
        f: sha256((HERE / f).read_bytes()).hexdigest()
        for f in (
            "Sello496.json",
            "Evaluacion496.jsonl",
            "Resultados496.json",
            "Comparacion496.csv",
        )
    }
    return dict(
        reference=chosen,
        scope="simulación retrospectiva de laboratorio",
        clinicalUse=False,
        previous="478R",
        timeControl="489T",
        criteria=results["criteria"],
        proof=proof,
        numeric=report,
    )


if __name__ == "__main__":
    data = reference(list(map(json.loads, ARCHIVE.read_text().splitlines())))
    (HERE / "Referencia496.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    print("Referencia experimental", data["reference"], data["numeric"]["total"]["496"])
