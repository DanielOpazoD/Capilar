"""Puntuación de los pronósticos, incluidas las abstenciones con perfil disponible."""

import json
from collections import Counter

import numpy as np

from metricas382 import HERE, load


def metrics(rows, prefix):
    def data(field):
        return np.asarray([float(r[prefix + "_" + field]) for r in rows])

    t = np.asarray([float(r["T"] or 0) for r in rows])
    hit = t > 0
    slow = t >= 6
    stops = np.asarray([r["case"] == "detenida" for r in rows])
    a = data("event")
    raw = data("raw")
    d = a[slow, None] - a[stops][None, :]
    low = data("low")
    high = data("high")
    guess = data("median")
    return {
        "n": len(rows),
        "brier": float(((a - hit) ** 2).mean()),
        "raw": float(((raw - hit) ** 2).mean()),
        "auc": float(((d > 0) + 0.5 * (d == 0)).mean()),
        "mae": float(abs(guess[slow] - t[slow]).mean()),
        "covered": int(((low <= t) & (t <= high) & slow).sum()),
        "width": float((high - low)[slow].mean()),
        "slow": int(slow.sum()),
        "calibration": [
            {
                "n": int(k.sum()),
                "observed": float(hit[k].mean()) if k.any() else None,
                "predicted": float(a[k].mean()) if k.any() else None,
            }
            for i in range(5)
            if (k := (np.minimum((a * 5).astype(int), 4) == i)) is not None
        ],
    }


def describe(rows):
    valid = [r for r in rows if int(r["valid"])]
    return {
        "models": {
            k: metrics(valid, k)
            for k in ("normal", "local", "errores", "ambos", "conjunto")
        },
        "actions": dict(Counter(r["decision"] for r in rows)),
        "fp": dict(
            Counter(
                r["light"] + "." + r["case"]
                for r in rows
                if r["stats"]["final"].get("fp")
            )
        ),
        "abstentions": dict(
            Counter(
                r["legacy"] if r["decision"] == "sin confirmación" else r["decision"]
                for r in rows
                if float(r["T"] or 0) >= 6 and not r["final_side"]
            )
        ),
    }


def main():
    rows = load("Evaluacion382.csv")
    output = {
        k: describe([r for r in rows if (r["tag"] == "estres") == (k == "estres")])
        for k in ("principal", "estres")
    }
    (HERE / "Probabilidad382.json").write_text(
        json.dumps(output, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    return output


if __name__ == "__main__":
    main()
