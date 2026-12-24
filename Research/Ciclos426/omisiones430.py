"""Diagnóstico posterior de abstenciones. No participa en las decisiones de 430."""

import json

from metricas430 import HERE, read


def diagnose(rows, pairs):
    lookup = {q["key"]: q for q in rows}

    def accepts(a):
        return float(a["conjunto_event"]) >= 0.5

    def near(a):
        guess = float(a["conjunto_median"])
        return abs(guess - float(a["T"])) < 0.5 and guess < 8

    result = {}
    for label, lo, hi in [("six", 6, 7), ("seven", 7, 8), ("slow", 6, 8)]:
        omitted = [
            (lookup[r["key"]], lookup[r["control"]])
            for r in pairs
            if lo <= float(r["T"]) < hi and not lookup[r["key"]]["stats"]["final"]
        ]
        ok = [(a, b) for a, b in omitted if near(a)]
        result[label] = {
            "omitted": len(omitted),
            "near": len(ok),
            "event": sum(accepts(a) for a, b in ok),
            "both": sum(accepts(a) and accepts(b) for a, b in ok),
            "separate": sum(accepts(a) and not accepts(b) for a, b in ok),
            "control": sum(accepts(b) for a, b in ok),
        }
    # Ejercicio ingenuo de aceptar la clasificación de la red en las abstenciones.
    no_response = [r for r in rows if not r["stats"]["final"]]
    result["naive"] = {
        "control": sum(not r["T"] and accepts(r) for r in no_response),
        "controlShort": sum(
            not r["T"] and accepts(r) and float(r["conjunto_median"]) < 8
            for r in no_response
        ),
        "lateAsShort": sum(
            float(r["T"] or 0) >= 8 and accepts(r) and float(r["conjunto_median"]) < 8
            for r in no_response
        ),
    }
    return result


if __name__ == "__main__":
    result = diagnose(
        read(), json.loads((HERE / "Pixeles430b.json").read_text())["pairs"]
    )
    print(result)
    (HERE / "Omisiones430.json").write_text(json.dumps(result, indent=2) + "\n")
