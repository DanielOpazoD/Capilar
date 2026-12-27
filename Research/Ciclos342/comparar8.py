"""Revisión secundaria del límite de ocho segundos y su réplica independiente."""

import csv
import json
import sys
from hashlib import sha256

import numpy as np

from control8 import protect
from evaluar346 import ROOT, metrics, read, score

MODES = ("base", "fecha", "protegido", "estricto", "amplio")


def check():
    for line in (ROOT / "Fijo8.txt").read_text().splitlines():
        value, name = line.split()
        assert sha256((ROOT / name).read_bytes()).hexdigest() == value


def predict():
    from auditar344 import check as prefix
    from conjunto344 import arrays, blinded
    from lector346 import coef, policy, verify
    from lector346 import predict as net
    from probar346 import bases, decisions
    from replica346 import records

    verify()
    rows = records()
    assert len(rows) == 160
    seen = set()
    for i in range(0, len(rows), 4):
        a, b, c, d = rows[i : i + 4]
        assert a["T"] == c["T"] and a["T"] and b["T"] is None and d["T"] is None
        for x, y in [(a, b), (c, d)]:
            z = prefix(x)
            assert z == prefix(y)
            seen.add(z)
    assert len(seen) >= 40
    z = arrays(blinded(rows), coef())
    clocks = net(z)
    decisions1 = decisions(bases("replica", rows), z, clocks, policy()["corrected"])
    # Campos de diagnóstico posteriores a la decisión. Ninguno altera admisiones ni tiempos.
    raw = net(z, False)
    for i, (r, d) in enumerate(zip(rows, decisions1, strict=True)):
        r["clockRaw"] = float(raw["t"][i]) if z["valid"][i] else None
        r["clockCorrected"] = float(clocks["t"][i]) if z["valid"][i] else None
        r["estimated_start"] = float(z["start"][i]) if z["valid"][i] else None
        d["protegido"] = protect(d["base"], d["fecha"])
        for name in MODES:
            for k in ("t", "at", "side"):
                r[name + "_" + k] = (d[name] or {}).get(k)
    verify()
    with (ROOT / "Replica346.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def parse(r, m):
    return (
        {k: float(r[m + "_" + k]) for k in ("t", "at", "side")} if r[m + "_t"] else None
    )


def summary():
    check()
    test = read("Examen346.csv")
    old = read("Archivo346.csv")
    replica = read("Replica346.csv")
    assert {int(r["seed"]) for r in replica} == set(range(28204001, 28204041))
    assert not {r["seed"] for r in test + old} & {r["seed"] for r in replica}
    assert len({r["key"] for r in test + old + replica}) == 1510
    assert len({r["sha"] for r in replica}) == len(replica) == 160
    rows = test + old + replica
    for r in rows:
        guarded = protect(parse(r, "base"), parse(r, "fecha"))
        if "protegido_t" in r:
            assert guarded == parse(r, "protegido")
        for k in ("t", "at", "side"):
            r["protegido_" + k] = str(guarded[k]) if guarded else ""
        if guarded:
            r["protegido_side"] = str(int(guarded["side"]))
        r["stats"] = {m: score(r, m) for m in MODES}
        assert r["base_side"] == r["protegido_side"]
        assert bool(r["base_t"]) == bool(guarded)
    groups = {
        "principal": [r for r in test if r["light"] != "base"],
        "examen": test,
        "archivo": old,
        "nominal": [r for r in replica if float(r["contrast"]) == 1],
        "amplificada": [r for r in replica if float(r["contrast"]) == 3.25],
        "replica": replica,
    }
    result = {}
    changes = []
    for i, r in enumerate(rows):
        if r["base_side"] != r["fecha_side"]:
            changes.append(
                dict(
                    set="examen" if i < 500 else "archivo" if i < 1350 else "replica",
                    **{
                        k: r[k]
                        for k in (
                            "key",
                            "seed",
                            "contrast",
                            "light",
                            "T",
                            "case",
                            "base_t",
                            "fecha_t",
                            "base_side",
                            "fecha_side",
                            "protegido_t",
                            "protegido_side",
                        )
                    },
                )
            )
    for g, x in groups.items():
        z = metrics(x, MODES)
        for m in MODES:
            z[m]["added_over"] = sum(
                int(
                    r["stats"][m].get("over", 0)
                    and not r["stats"]["base"].get("over", 0)
                )
                for r in x
            )
            z[m]["added_under"] = sum(
                int(
                    r["stats"][m].get("under", 0)
                    and not r["stats"]["base"].get("under", 0)
                )
                for r in x
            )
            z[m]["changed"] = sum(r[m + "_side"] != r["base_side"] for r in x)
        b, p = z["base"], z["protegido"]
        assert p["changed"] == p["added_false"] == 0 and p["valid"] == b["valid"]
        if g in ("nominal", "amplificada"):
            assert b["n"] == b["controls"] == 40
            assert (
                len({r["seed"] for r in x if r["T"]})
                == len({r["seed"] for r in x if not r["T"]})
                == 40
            )
        result[g] = z
    # Análisis exploratorio sobre los mismos desenlaces a dos amplitudes.
    pairs = {}
    for field in ("clockRaw", "clockCorrected", "estimated_start"):
        x = []
        for i in range(0, len(replica), 4):
            u, v = replica[i], replica[i + 2]
            assert (
                u["T"] == v["T"]
                and u["T"]
                and u["start"] == v["start"]
                and u["seed"] == v["seed"]
            )
            if u[field] and v[field]:
                target = float(u["start"] if field == "estimated_start" else u["T"])
                x.append([float(u[field]) - target, float(v[field]) - target])
        a = np.asarray(x)
        delta = a[:, 1] - a[:, 0]
        pairs[field] = {
            "hands": len(x),
            "mae": abs(a).mean(0).tolist(),
            "bias": a.mean(0).tolist(),
            "shift": float(abs(delta).mean()),
            "later": int((delta > 0).sum()),
            "delta": float(delta.mean()),
        }
    result["pairs"] = pairs
    result["replicated"] = all(
        result[g]["protegido"]["joint"] > result[g]["base"]["joint"]
        and result[g]["protegido"]["mae"] < result[g]["base"]["mae"]
        for g in ("nominal", "amplificada")
    )
    with (ROOT / "Cambios8.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(changes[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(changes)
    (ROOT / "Control8.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    return result


if __name__ == "__main__":
    check()
    if "leer" in sys.argv:
        predict()
    print("Mejora replicada", summary()["replicated"])
