"""Diagnóstico de errores por etapa, sin variar la decisión ni los umbrales."""

import json
from collections import Counter, defaultdict

import numpy as np

from metricas394 import HERE, read

METHODS = ("anterior", "ultima", "final")
ARMS = ("normal", "doble", "pares", "ambos", "conjunto")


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
    for arm in ("previa", "ultima", *ARMS):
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
        "physics_changes": sum(
            (r["final_side"], r["final_t"]) != (r["sinFisica_side"], r["sinFisica_t"])
            for r in rows
        ),
    }


def main():
    rows = read()
    result = {"all": audit(rows)}
    for key in ("family", "crf", "motion", "light", "glove", "tag"):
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
    (HERE / "Auditoria394.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
