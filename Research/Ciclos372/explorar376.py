"""Exploración posterior a la evaluación. No altera la decisión sellada."""

import json

from comparar375 import measure, rows
from metricas376 import HERE, load
from politica375 import decide


def rejected(rr):
    candidates = [s for valid, a, b, s in rr if valid and s and max(a, b) < 0]
    return {
        k: sum(s.get(k, 0) for s in candidates)
        for k in ("fp", "valid", "joint", "useful")
    }


def main():
    dev = rows()

    def prior(r):
        f = r["f"]
        v = decide(r["old"]["revisada"], r["m"], r["p"], r["e"], f, "central")[0]
        return r["m"]["valid"], f["central"]["ev"], f["multi"]["ev"], measure(r, v)

    d = {"abiertos": rejected(map(prior, dev))}
    for k in ("principal", "estres"):
        d[k] = rejected(
            (
                int(r["valid"]),
                float(r["net_central_ev"]),
                float(r["net_multi_ev"]),
                r["stats"]["final"],
            )
            for r in load("Evaluacion376.csv")
            if (r["tag"] == "estres") == (k == "estres")
        )
    (HERE / "Exploracion376.json").write_text(json.dumps(d, indent=2) + "\n")
    print(d)


if __name__ == "__main__":
    main()
