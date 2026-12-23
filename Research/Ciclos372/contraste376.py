"""Análisis descriptivo de curvas sin seleccionar por aceptación final."""

import json
from collections import Counter

import numpy as np

from metricas376 import HERE, load


def describe(rr, curves):
    good = [r for r in rr if int(r["valid"])]
    long = [r for r in good if float(r["T"] or 0) >= 8]
    short = [r for r in good if 6 <= float(r["T"] or 0) < 8]
    stop = [r for r in good if r["case"] == "detenida"]

    def filters(group):
        return {
            "n": len(group),
            "independent": sum(
                float(r["low8"]) >= 0.105 and float(r["upper"]) <= 0.095 for r in group
            ),
            "same": sum(
                float(r["joint"]) >= 0.5 and float(r["drop_min"]) > 0.02 for r in group
            ),
            "full": sum(r["decision"] == "prolongado" for r in group),
        }

    def net(k):
        def deficit(g, model):
            return np.array([np.mean(curves[r["key"]][model][-2:]) for r in g])

        d = deficit(long + short + stop, k)
        target = deficit(long + short + stop, "target")
        pos = deficit(long + short, k)
        neg = deficit(stop, k)
        delta = neg[:, None] - pos[None, :]
        return {
            "mae": float(np.abs(d - target).mean()),
            "bias": float(np.mean(d - target)),
            "auc": float(((delta > 0) + 0.5 * (delta == 0)).mean()),
            "stopsBelow": int(np.sum(neg <= 0.1)),
        }

    def clock(k, g):
        error = np.array([float(r[k]) - float(r["T"]) for r in g])
        return {
            "n": len(error),
            "mae": float(abs(error).mean()),
            "bias": float(error.mean()),
            "hits": int((abs(error) < 0.5).sum()),
        }

    return {
        "support": {
            name: filters(group)
            for name, group in [("late", long), ("target", short), ("stop", stop)]
        },
        "color": {k: net(k) for k in ("prior", "central", "multi")},
        "clocks": {
            k: {"target": clock(k, short), "late": clock(k, long)}
            for k in ("clock", "net_central_t", "net_multi_t", "net_mix_t")
        },
        "remaining": dict(
            Counter(
                r["light"] + "." + r["case"]
                for r in rr
                if r["stats"]["final"].get("fp")
            )
        ),
        "rejected": dict(
            Counter(
                r["decision"]
                if r["decision"] != "sin evidencia suficiente"
                else r["reason"]
                for r in rr
                if float(r["T"] or 0) >= 6 and not r["final_side"]
            )
        ),
    }


def main():
    rows = load("Evaluacion376.csv")
    c = json.loads((HERE / "Curvas376.json").read_text())
    result = {
        k: describe([r for r in rows if (r["tag"] == "estres") == (k == "estres")], c)
        for k in ("principal", "estres")
    }
    (HERE / "Contraste376.json").write_text(
        json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    return result


if __name__ == "__main__":
    main()
