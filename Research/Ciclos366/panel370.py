"""Informe HTML autónomo con resultados y parejas de las pruebas independientes."""

import json

from confirmar370 import records
from metricas370 import HERE, METHODS, STAGES, read


def margins(rows, curves):
    """Diagnóstico posterior. No interviene en ninguna admisión."""

    def bounds(r, model):
        if model == "robust":
            return float(r["low8"]), float(r["upper"])
        names = ("simple", "pares") if model == "both" else (model,)
        series = [curves[r["key"]][name] for name in names]
        return min(c[30] for c in series), max(sum(c[-2:]) / 2 for c in series)

    def evaluate(subset, model):
        pairs = [bounds(r, model) for r in subset if float(r["tracking"])]
        return {
            "n": len(pairs),
            "pending": sum(a >= 0.105 for a, b in pairs),
            "finished": sum(b <= 0.095 for a, b in pairs),
            "both": sum(a >= 0.105 and b <= 0.095 for a, b in pairs),
        }

    subsets = {
        "late": [r for r in rows if float(r["T"] or 0) >= 8],
        "short": [r for r in rows if 6 <= float(r["T"] or 0) < 8],
        "stop": [r for r in rows if r["case"] == "detenida"],
    }
    return {
        m: {k: evaluate(s, m) for k, s in subsets.items()}
        for m in ("target", "old", "simple", "pares", "both", "robust")
    }


def pack(suffix):
    original = suffix == "370"
    results = json.loads((HERE / f"Resultados{suffix}.json").read_text())
    curves = json.loads((HERE / f"Curvas{suffix}.json").read_text())
    rr = read()[:840] if original else records()
    names = ["base", "principal", "candidato"] + ([] if original else ["revisada"])

    def case(r):
        return {
            "key": r["key"],
            "hand": r["seed"],
            "bank": r["tag"],
            "type": r["case"],
            "t": r["T"],
            "limit": r["limit"],
            "light": r["light"],
            "crf": r["crf"],
            "family": r["family"],
            "decision": r["reason"],
            "revision": r.get("revision"),
            "track": r["tracking"] == "1.0",
            "measurements": {k: [r[k + "_side"], r[k + "_t"]] for k in names},
            "duo": r["sibling"],
            "collision": False,
            "flags": r["stats"][names[-1]],
            "curves": curves[r["key"]],
        }

    items = {r["key"]: case(r) for r in rr}
    counts = {}
    for r in rr:
        counts[r["sha"]] = counts.get(r["sha"], 0) + 1
    for r in rr:
        items[r["key"]]["collision"] = counts[r["sha"]] > 1
    assert items.keys() == curves.keys()
    return {
        "groups": {
            k: results["groups"][k]
            for k in ("principal", "estres", "examen", "replica")
        },
        "bounds": results["bootstrap"]["slow"],
        "margins": {
            bank: margins(
                [
                    r
                    for r in rr
                    if (
                        r["tag"] != "estres"
                        if bank == "principal"
                        else r["tag"] == bank
                    )
                ],
                curves,
            )
            for bank in ("principal", "estres", "examen", "replica")
        },
        "gate": results["gate"],
        "unique": results["unique"],
        "contrast": results["contrast"],
        "cases": items,
    }


def main(preview=False):
    results = json.loads((HERE / "Resultados370.json").read_text())
    db = {
        "initial": pack("370"),
        "physics": results["optical"],
        "stages": STAGES,
        "methods": METHODS,
    }
    if not preview:
        db["fresh"] = pack("370R")
    raw = json.dumps(
        db, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).replace("<", "\\u003c")
    (HERE / "Capilar370.html").write_text(
        (HERE / "panel.html.in").read_text().replace("__DATA__", raw)
    )


if __name__ == "__main__":
    import sys

    main("--preview" in sys.argv)
