"""Diagnóstico de errores por etapa, sin variar la decisión ni los umbrales."""

import json
from collections import Counter, defaultdict

import numpy as np

from metricas400 import HERE, read

METHODS = ("anterior", "ultima", "referencia", "final")
ARMS = ("normal", "local", "especial", "ambos", "conjunto")


def average(v):
    return float(np.mean(v)) if len(v) else None


def margins(rows):
    bykey = defaultdict(dict)
    for r in rows:
        if r["case"] == "nula":
            continue
        key = tuple(r[k] for k in ("seed", "family", "crf", "motion", "light"))
        bykey[key][r["case"]] = r
    pairs = [(g["llega"], g["detenida"]) for g in bykey.values()]
    usable = [(a, b) for a, b in pairs if int(a["valid"]) and int(b["valid"])]
    report = {"pairs": len(pairs), "observed": len(usable)}
    for arm in ("previa", "ultima", "referencia", *ARMS):
        name = arm + "_event"
        x = np.array([float(a[name]) - float(b[name]) for a, b in usable])
        report[arm] = {
            "higher": int((x > 1e-5).sum()),
            "tie": int((np.abs(x) <= 1e-5).sum()),
            "lower": int((x < -1e-5).sum()),
            "gap": average(x),
        }
    for k in METHODS:
        report[k + "_paired_success"] = sum(
            bool(a["stats"][k].get("useful")) and not b[k + "_side"] for a, b in pairs
        )
    return report


def audit(rows):
    pairs = margins(rows)
    valid = [r for r in rows if int(r["valid"])]
    real = [r for r in rows if r["T"]]
    target = [r for r in real if float(r["T"]) < 8]
    signal = [r for r in target if int(r["valid"])]

    def stratum(x):
        out = {}
        for key in METHODS:
            subset = [r for r in x if r["stats"][key].get("valid")]
            starts = [
                abs(float(r["origin"]) - float(r["start"]))
                for r in subset
                if int(r["valid"])
            ]
            out[key] = {
                "decisions": len(subset),
                "hands": len({r["seed"] for r in subset}),
                "onset_n": len(starts),
                "onset_mae": average(starts),
                "ahead": sum(
                    float(r[key + "_t"]) <= float(r["T"]) - 0.5 for r in subset
                ),
                "behind": sum(
                    float(r[key + "_t"]) >= float(r["T"]) + 0.5 for r in subset
                ),
                "joint": sum(r["stats"][key]["joint"] for r in subset),
            }
        return out

    reasons = {}
    for label, sub in [
        ("target", target),
        ("long", [r for r in real if float(r["T"]) >= 8]),
        ("controls", [r for r in rows if not r["T"]]),
    ]:
        reasons[label] = dict(
            Counter(r["decision"] for r in sub if not r["final_side"])
        )
    head = {}
    for arm in ARMS:
        err = [float(r[arm + "_before"]) - float(r["T"]) for r in signal]
        head[arm] = {
            "mae": average(np.abs(err)),
            "bias": average(err),
            "hit": sum(abs(e) < 0.5 for e in err),
            "brier": average(
                [(float(r[arm + "_event"]) - int(bool(r["T"]))) ** 2 for r in valid]
            ),
        }
    bins = []
    for i in range(10):
        cell = [r for r in valid if min(9, int(float(r["conjunto_event"]) * 10)) == i]
        bins.append(
            {
                "n": len(cell),
                "mean": average([float(r["conjunto_event"]) for r in cell]),
                "observed": average([int(bool(r["T"])) for r in cell]),
            }
        )
    common = [
        r
        for r in target
        if r["stats"]["anterior"].get("valid") and r["stats"]["final"].get("valid")
    ]
    return {
        "pairs": pairs,
        "profiles": len(valid),
        "n_target": len(target),
        "profile_target": len(signal),
        "clock_if_forced": head,
        "probability": bins,
        "numeric_target": stratum(target),
        "common": stratum(common),
        "refused": reasons,
        "alarms": dict(
            Counter(
                (r["case"] + " / " + r["light"] + " / " + r["crf"])
                for r in rows
                if r["stats"]["final"].get("fp")
            )
        ),
        "policy_changes": {
            k: sum(
                (r["final_side"], r["final_t"]) != (r[k + "_side"], r[k + "_t"])
                for r in rows
            )
            for k in ("sinCalidad", "sinLado", "sinExperto")
        },
        "boundary": boundary(valid),
    }


def boundary(rows):
    """Comparar cuatro estados con derivar el lado de la densidad del reloj."""
    if not rows:
        return {}
    y = np.array(
        [
            int(r["case"] == "detenida") if not r["T"] else 2 + int(float(r["T"]) >= 8)
            for r in rows
        ]
    )
    event = np.array([float(r["conjunto_event"]) for r in rows])
    p8 = np.array([float(r["conjunto_p8"]) for r in rows])
    p = np.array([[float(r[t]) for t in ["P0", "Ps", "Pshort", "Plong"]] for r in rows])

    def stats(prob):
        return {
            "brier": average(((np.eye(3)[np.maximum(y - 1, 0)] - prob) ** 2).sum(1)),
            "matrix": np.bincount(
                3 * np.maximum(y - 1, 0) + prob.argmax(1), minlength=9
            )
            .reshape(3, 3)
            .tolist(),
        }

    return {
        "n": len(y),
        "four": stats(np.c_[p[:, :2].sum(1), p[:, 2:]]),
        "clock": stats(np.c_[1 - event, event * (1 - p8), event * p8]),
        "confusion": np.bincount(4 * y + p.argmax(1), minlength=16)
        .reshape(4, 4)
        .tolist(),
    }


def main():
    rows = read()
    result = {"all": audit(rows)}
    for key in ("family", "crf", "motion", "light", "glove", "contrast", "tag"):
        result[key] = {
            val: audit([r for r in rows if r[key] == val])
            for val in sorted({r[key] for r in rows})
            if val != "nula"
        }
    hands = {}
    for seed in sorted({r["seed"] for r in rows}):
        rr = [r for r in rows if r["seed"] == seed]
        hands[seed] = {
            k: {
                field: sum(r["stats"][k].get(field, 0) for r in rr)
                for field in ("joint", "valid", "useful", "fp", "under")
            }
            for k in METHODS
        }
    result["hands"] = hands
    (HERE / "Auditoria400.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
