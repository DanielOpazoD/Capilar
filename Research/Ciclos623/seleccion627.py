"""Elección preespecificada frente al lector 621. La exploración 626B no es elegible."""

import json

from referencia625 import WORK

WORLDS = ("normal", "adaptada")
OPTIONS = ("621", "626T", "626S", "626R", "627")


def choose(report, options=OPTIONS):
    def metrics(mode):
        return [report[w]["modelos"][mode] for w in WORLDS]

    def delta(m):
        return m["maeComun"] - m["maeComun621"]

    def eligible(mode):
        return all(
            m["fpNuevo"] == 0 and m["anticipaNueva"] == 0 and delta(m) <= 0.005
            for m in metrics(mode)
        )

    def mean(mode, key):
        return sum(key(m) for m in metrics(mode)) / len(WORLDS)

    accepted = {k: eligible(k) for k in options}
    balance = {k: mean(k, lambda v: v["u2"]) for k in options}
    timing = {k: mean(k, delta) for k in options}
    best = max(
        (k for k in options if accepted[k]), key=lambda k: (balance[k], -timing[k])
    )
    return {
        "lector": best,
        "elegibles": accepted,
        "balance": balance,
        "cambioErrorComun": timing,
    }


if __name__ == "__main__":
    result = choose(json.loads((WORK / "Resultados627.json").read_text()))
    print(json.dumps(result, indent=2))
    (WORK / "Decision627.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
