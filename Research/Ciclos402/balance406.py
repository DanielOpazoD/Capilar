"""Controles de selección, predicción constante y separabilidad por pareja."""

import json
from collections import Counter

import numpy as np

from metricas406 import HERE, compare, read


def timing(rows, k):
    scored = [r for r in rows if r["stats"][k].get("valid")]
    if not scored:
        return {"n": 0}
    t = np.array([float(r["T"]) for r in scored])
    est = np.array([float(r[k + "_t"]) for r in scored])
    return {
        "n": len(t),
        "mae": float(abs(t - est).mean()),
        "constant": float(abs(t - 7.5).mean()),
        "hits": int(sum(abs(t - est) < 0.5)),
        "constantHits": int(sum(abs(t - 7.5) < 0.5)),
        "bias": float((est - t).mean()),
        "timesMean": float(est.mean()),
        "timesSD": float(est.std()),
    }


def analysis(rows):
    short = [r for r in rows if r["T"] and float(r["T"]) < 8]
    out = {}
    for key in ("anterior", "ultima", "referencia"):
        common = [
            r for r in short if all(r["stats"][k].get("valid") for k in (key, "final"))
        ]
        gains = [r for r in short if not r["stats"][key].get("valid")]
        hands = Counter()
        for r in short:
            hands[r["seed"]] += r["stats"]["final"].get("joint", 0) - r["stats"][
                key
            ].get("joint", 0)
        out[key] = {
            "common": compare(common, "final", key),
            "added": timing(gains, "final"),
            "up": sum(d > 0 for d in hands.values()),
            "down": sum(d < 0 for d in hands.values()),
        }
    out["clocks"] = {
        k: timing(short, k) for k in ("anterior", "referencia", "final", "sinFoco")
    }
    pairs = json.loads((HERE / "Pixeles406b.json").read_text())["pairs"]
    lookup = {r["key"]: r for r in rows}
    series = []
    for p in pairs:
        a, b = lookup[p["key"]], lookup[p["control"]]
        if int(a["valid"]) and int(b["valid"]):
            label = float(a["referencia_event"]) - float(b["referencia_event"]) > 0.05
            series.append(
                (
                    float(a["info"]),
                    label,
                    float(a["conjunto_event"]) - float(b["conjunto_event"]) > 0.05,
                )
            )
    d = np.array(series)
    out["signal"] = {
        "n": len(d),
        "brier": float(np.mean((d[:, 0] - d[:, 1]) ** 2)),
        "quartiles": [
            d[g].mean(0).tolist() for g in np.array_split(d[:, 0].argsort(), 4)
        ],
    }
    out["bands"] = {}
    for low, high in [(7, 7.5), (7.5, 8), (8, 8.25), (8.25, 8.51)]:
        z = [r for r in rows if low <= float(r["T"] or 0) < high]
        out["bands"][str(low)] = {"n": len(z), "hands": len({r["seed"] for r in z})}
        for k in ("anterior", "referencia", "final"):
            out["bands"][str(low)][k] = {
                name: sum(r["stats"][k].get(name, 0) for r in z)
                for name in ("valid", "long", "answer", "under", "joint")
            }
    return out


if __name__ == "__main__":
    (HERE / "Balance406.json").write_text(
        json.dumps(analysis(read()), allow_nan=False, indent=2) + "\n"
    )
