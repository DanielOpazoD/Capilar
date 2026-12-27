"""Contraste descriptivo del avance posterior entre parejas históricas."""

import csv
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np

from optica403 import extract

HERE = Path(__file__).resolve().parent
EPS = 1e-5
ARM = {"antes": 1, "despues": 2, "cambio": 3, "voto": 5, "huella": 9}
SEED = 403
N = 10_000


def load(mod, folder, version):
    with (
        HERE.parent / f"Ciclos{folder}" / f"Evaluacion{version}.csv"
    ).open() as stream:
        records = {r["key"]: r for r in csv.DictReader(stream)}
    pairs = defaultdict(dict)
    for tag in mod.GROUPS:
        data = mod.profiles(tag)
        features = extract(data)
        for i, row in enumerate(mod.read(tag)):
            r = records.pop(row["key"])
            assert r["sha"] == row["sha"] and r["tag"] == tag
            assert bool(data["valid"][i]) == bool(int(r["valid"]))
            assert abs(float(r["origin"]) - data["start"][i]) < 1e-4
            if r["case"] == "nula":
                continue
            k = tuple(r[f] for f in ("seed", "family", "motion", "light", "crf"))
            assert r["case"] not in pairs[k]
            pairs[k][r["case"]] = (r, features[i])
    assert not records and len(pairs) == 384
    for group in pairs.values():
        yield group["llega"], group["detenida"]


def feature(entry, t, anchor):
    row, x = entry
    if anchor == "reloj":
        when = float(row["conjunto_median"])
    elif anchor == "fijo":
        when = 8.0
    elif anchor == "simulador":
        when = t + float(row["start"]) - float(row["origin"])
    else:
        raise ValueError(anchor)
    i = int(np.clip(np.rint((when - 0.50) / 0.25), 0, 37))
    f = x[i]
    return {
        "valid": int(row["valid"]),
        "apoyo": bool(f[0] > 0),
        "evento": float(row["conjunto_event"]),
        **{k: float(f[j]) for k, j in ARM.items()},
    }


def paired(a, b, anchor):
    t = float(a[0]["T"])
    u, v = feature(a, t, anchor), feature(b, t, anchor)
    return {
        "t": t,
        "tag": a[0]["tag"],
        "seed": a[0]["seed"],
        "family": a[0]["family"],
        "valid": u["valid"] and v["valid"],
        "a": u,
        "b": v,
        "supported": u["apoyo"] and v["apoyo"],
    }


def positive(d):
    return 1.0 if d > EPS else 0.5 if abs(d) <= EPS else 0.0


def interval(rows):
    # Mantener la composición de cada serie y todas las parejas de cada mano.
    counts = defaultdict(lambda: defaultdict(lambda: np.zeros(2)))
    for r in rows:
        x = counts[r["tag"]][r["seed"]]
        if r["valid"] and r["supported"]:
            x[0] += positive(r["a"]["despues"] - r["b"]["despues"])
            x[1] += 1
    total = np.zeros((N, 2))
    rng = np.random.default_rng(SEED)
    for tag in sorted(counts):
        a = np.stack(list(counts[tag].values()))
        total += a[rng.integers(len(a), size=(N, len(a)))].sum(1)
    y = total[total[:, 1] > 0]
    return {
        "n": len(y),
        "interval": np.percentile(y[:, 0] / y[:, 1], [2.5, 97.5]).tolist()
        if len(y)
        else [],
    }


def compare(rows, name):
    if not rows:
        return {"n": 0}
    a, b = np.array([[r[q][name] for r in rows] for q in ["a", "b"]])
    diff = a - b
    return {
        "n": len(rows),
        "higher": int((diff > EPS).sum()),
        "ties": int((abs(diff) <= EPS).sum()),
        "lower": int((diff < -EPS).sum()),
        "fraction": float(np.mean([positive(d) for d in diff])),
        "medianDifference": float(np.median(diff)),
        "positiveCase": int((a > EPS).sum()),
        "positiveControl": int((b > EPS).sum()),
        "positiveOnlyCase": int(((a > EPS) & (b <= EPS)).sum()),
        "positiveOnlyControl": int(((a <= EPS) & (b > EPS)).sum()),
    }


def report(rows):
    v = [r for r in rows if r["valid"]]
    w = [r for r in v if r["supported"]]
    counts = defaultdict(lambda: [0, 0])
    for r in rows:
        s = counts[r["seed"]]
        s[0] += 1
        s[1] += int(r["valid"] and r["supported"])
    return {
        "n": len(rows),
        "valid": len(v),
        "supported": len(w),
        "hands": len(counts),
        "observedHands": sum(int(s[1] > 0) for s in counts.values()),
        "pairsPerHand": dict(counts),
        "postInterval": interval(rows),
        "measures": {k: compare(w, k) for k in [*ARM, "evento"]},
        "validOnly": {k: compare(v, k) for k in ("huella", "evento")},
        "missing": {
            k: compare([r for r in v if not r["supported"]], k)
            for k in ("huella", "evento")
        },
    }


def study(rows):
    results = {}
    for anchor in ("reloj", "fijo", "simulador"):
        rr = [paired(a, b, anchor) for a, b in rows]
        focus = [r for r in rr if 7 <= r["t"] <= 8.5]
        results[anchor] = {
            "todos": report(rr),
            "objetivo": report(focus),
            **{
                k: report([r for r in focus if r["family"] == k])
                for k in ("hill", "doble")
            },
            **{
                k: report([r for r in focus if r["tag"] == k])
                for k in ("examen", "replica")
            },
        }
    return results


def main():
    import banco390
    import banco400

    result = {}
    for mod, folder, version in [(banco390, 390, 394), (banco400, 396, 400)]:
        data = study(list(load(mod, folder, version)))
        result[str(version)] = data
        for mode, parts in data.items():
            for k, s in parts.items():
                if mode != "reloj" and k not in ("objetivo", "doble"):
                    continue
                d = s["measures"]["despues"]
                print(
                    version,
                    mode,
                    k,
                    s["n"],
                    s["supported"],
                    s["observedHands"],
                    d.get("higher"),
                    d.get("ties"),
                    d.get("lower"),
                    *[
                        round(x["fraction"], 3) if x["n"] else None
                        for x in s["measures"].values()
                    ],
                    d.get("positiveCase"),
                    d.get("positiveControl"),
                    np.round(s["postInterval"]["interval"], 2),
                )
    files = [
        "optica403.py",
        "Protocolo403.md",
        "../Ciclos390/referencia392.py",
        "../Ciclos390/Respuesta392.json",
        "../Ciclos390/Evaluacion394.csv",
        "../Ciclos396/Evaluacion400.csv",
    ]
    result["sha256"] = {f: sha256((HERE / f).read_bytes()).hexdigest() for f in files}
    (HERE / "Estudio403.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
