"""Comparador local de las observaciones, con pares reproducibles de la prueba 588."""

import json

import numpy as np

from banco584 import HERE, WORK


def pair(name, kind):
    rows = json.loads((WORK / f"{name}_y.json").read_text())
    with np.load(WORK / f"{name}_x.npz") as f:
        x, b = f["luz"], f["brillo"]
    old = np.load(WORK / f"{name}_decision.npz")["c588"]
    new = np.load(WORK / f"{name}_veto.npz")["c588b"]
    group = {r["grupo"]: i for i, r in enumerate(rows) if r["caso"] == "llega"}
    options = []
    for k, r in enumerate(rows):
        if r["caso"] != kind:
            continue
        i = group[r["grupo"]]
        if not np.isfinite(new[i]) or not np.array_equal(x[i, :, 0], x[k, :, 0]):
            continue
        if kind == "testigos" and (not np.isfinite(old[k]) or np.isfinite(new[k])):
            continue
        if kind == "copia":
            assert np.array_equal(x[i], x[k]) and np.array_equal(b[i], b[k])
        if kind == "reflejo" and not np.isfinite(new[k]):
            continue
        options.append((abs(rows[i]["verdad"] - 6.5), i, k))
    _, i, j = min(options)

    def encode(k):
        obs = np.column_stack([x[k, :, :3], b[k, :, 2:].mean(1)])

        def time(t):
            return round(float(t[k]), 3) if np.isfinite(t[k]) else None

        return {
            "obs": np.round(obs.T.astype(float), 6).tolist(),
            "original": time(old),
            "final": time(new),
        }

    return {
        "a": encode(i),
        "b": encode(j),
        "grupo": rows[i]["grupo"],
        "t": round(rows[i]["verdad"], 3),
    }


def main():
    results = json.loads((HERE / "Replica588B.json").read_text())
    data = {
        k: {
            m: {
                "ok": r[m]["bandas"]["todos"]["aciertos"],
                "fp": r[m]["fp"],
                "mae": r[m]["bandas"]["todos"]["mae"],
                "late": r[m]["bandas"]["lento"]["aciertos"],
                "new": r[m]["nuevos"],
            }
            for m in ["c582", "c588", "c588b"]
        }
        | {
            "pos": r["llegadas"],
            "ctrl": r["controles"],
            "slow": r["c582"]["bandas"]["lento"]["total"],
        }
        for k, r in results.items()
    }
    examples = [
        pair("nuevo", "lateralA"),
        pair("retoB", "testigos"),
        pair("retoB", "reflejo"),
        pair("retoB", "copia"),
    ]
    print([(v["grupo"], v["t"], v["b"]["final"]) for v in examples])
    dest = HERE / "ejemplos"
    dest.mkdir(exist_ok=True)
    rows = json.loads((WORK / "retoB_y.json").read_text())
    with np.load(WORK / "retoB_x.npz") as f:
        x, b = f["luz"], f["brillo"]
    for r in ["llega", "testigos"]:
        i = next(
            j
            for j, v in enumerate(rows)
            if v["grupo"] == examples[1]["grupo"] and v["caso"] == r
        )
        np.savez_compressed(
            dest / (r + ".npz"), tiempo=np.arange(101) / 10, luz=x[i], brillo=b[i]
        )
    (HERE / "Capilar588.html").write_text(
        (HERE / "visor.html.in")
        .read_text()
        .replace("__DATOS__", json.dumps(data, allow_nan=False))
        .replace("__PARES__", json.dumps(examples, allow_nan=False))
    )


if __name__ == "__main__":
    main()
