"""Diagnóstico posterior al examen. Ningún perfil híbrido llega al lector."""

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "build/ciclos318"
OUT = HERE / "Contraste323.csv"
GROUPS = ("testigos", "zonas", "momentos")
EXAMPLE = "899db7aae1658227c46519cc"


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def export():
    from sello322 import verify
    from senal321 import predict

    verify()
    table = []
    for name in ["examen", "confirmacion", "frontera"]:
        source = BASE / "lectura" / name / "entradas/Aestres.npz"
        members = json.loads(source.with_suffix(".json").read_text())
        with np.load(source, allow_pickle=False) as f:
            obs = f["profile"]
            keys = {
                r["key"]: r["index"]
                for r in members
                if r["index"] is not None and f["geom"][r["index"]]
            }
        twins = [
            r
            for r in rows(HERE / "Identidad323.csv")
            if r["bank"] == name and r["event"] in keys and r["control"] in keys
        ]
        a, b = (obs[[keys[r[k]] for r in twins]] for k in ("event", "control"))
        diff = np.abs(a.astype(float) - b)
        changed = (diff > 0).any(2)
        index = np.repeat(np.array([1, 2, 4]), [14, 52, 26])
        predictions = []
        for mask in range(8):
            x = np.where((index & mask) > 0, a, b)
            pred = predict(x)[:, 2:, 0].mean(1)
            predictions.append(pred)
        for i, r in enumerate(twins):
            table.append(
                dict(
                    control=r["control"],
                    event=r["event"],
                    first=int(changed[i].argmax()) if changed[i].any() else -1,
                    n=int(changed[i].sum()),
                    **{f"p{k}": p[i] for k, p in enumerate(predictions)},
                )
            )
        print(name, len(twins), flush=True)
    verify()
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, table[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(table)


def decompose(v):
    # Contribución marginal media en todos los órdenes de intercambio de los tres bloques.
    return {
        name: sum(
            (v[m | bit] - v[m]) * (1 / 6 if m.bit_count() == 1 else 1 / 3)
            for m in range(8)
            if not m & bit
        )
        for name, bit in zip(GROUPS, (1, 2, 4), strict=True)
    }


def audit():
    original = rows(HERE / "Identidad323.csv")
    by = {r["control"]: r for r in original}
    assert len(by) == 1152
    delay = [
        round(float(r["first"]) * 30) - int(np.ceil(float(r["T"]) * 30))
        for r in original
        if r["first"]
    ]
    tests = rows(OUT)
    profiles = {r["key"]: r for r in rows(HERE / "Perfiles323.csv")}
    comparable = {k for k, r in by.items() if r["event"] in profiles and k in profiles}
    assert len(tests) == len(comparable) and {r["control"] for r in tests} == comparable
    out = {
        "pairs": len(by),
        "distinct": len(delay),
        "late": sum(d > 0 for d in delay),
        "afterHalf": sum(d > 15 for d in delay),
        "maxFrames": max(delay),
    }
    valid = []
    for test in tests:
        k = test["control"]
        record = by[k]
        assert record["event"] == test["event"]
        v = [float(test[f"p{i}"]) for i in range(8)]
        parts = decompose(v)
        gap = v[7] - v[0]
        assert abs(sum(parts.values()) - gap) < 1e-6
        assert abs(v[0] - float(profiles[k]["p322"])) < 1e-5
        assert abs(v[7] - float(profiles[test["event"]]["p322"])) < 1e-5
        valid.append(
            {
                "bank": record["bank"],
                "same": int(test["first"]) == -1,
                "gap": gap,
                **parts,
            }
        )
        if k == EXAMPLE:
            out["example"] = {
                "key": k,
                "event": test["event"],
                "unchanged": int(test["first"]),
                "changed": int(test["n"]),
                "firstPixel": float(record["first"]),
                "firstWindow": 0.5 + int(test["first"]) * 0.25,
                "pEvent": v[7],
                "pControl": v[0],
                "gap": gap,
                **parts,
            }
    for name, subset in [
        ("all", valid),
        ("primary", [r for r in valid if r["bank"] != "frontera"]),
        ("boundary", [r for r in valid if r["bank"] == "frontera"]),
    ]:
        out[name] = {
            "n": len(subset),
            "same": sum(r["same"] for r in subset),
            "wrongOrder": sum(r["gap"] < 0 for r in subset),
            "ties": sum(r["gap"] == 0 for r in subset),
            "within5pp": sum(abs(r["gap"]) < 0.05 for r in subset),
            "mean": {
                k: float(np.mean([r[k] for r in subset])) for k in ("gap", *GROUPS)
            },
        }
    print(out)
    (HERE / "Contraste323.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "--exportar" in sys.argv:
        export()
    audit()
