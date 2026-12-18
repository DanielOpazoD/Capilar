"""Localizar pérdidas en las decisiones anteriores y comprobar si los recuentos cuadran."""

import csv
import sys
from collections import Counter
from itertools import chain

from capas66 import save
from historico71 import eligible
from politica70 import profile

from banco73 import HERE, ROOT
from evaluar_b73 import BANKS, NEW
from politica_b73 import verify
from relectura73 import read


def factors(p):
    v, s = p["reference"], p["signal"]
    if not v or not s:
        return ["sin registro"]
    a = profile(v, s)
    tests = {
        "interrupción": v["interrupted"],
        "registro local": v["support"] < 10
        or v["regions"] < 7
        or v["stable"] > 3
        or v["clip"] > 0.24,
        "poco cambio": v["drop"] < 0.10,
        "señal débil": a["snr"] <= 2.5,
        "reloj de 5 s o menos": min(a["old"], a["t"]) <= 5,
        "evidencia previa baja": a["value"] <= -1,
    }
    reasons = [k for k, t in tests.items() if t]
    assert (not reasons) == eligible(v, s)
    return reasons


def diagnose(labels, cohorts):
    data = []
    for k in cohorts:
        for name in ("examen", "replica"):
            home = BANKS[k][0]
            for p in read(home / f"{name}-lectores.json"):
                r = labels[k, name, p["key"]]
                if r["t90_71"]:
                    reason = ["conservada"]
                else:
                    reason = factors(p)
                    assert (not reason) == bool(int(r["pasa_filtro"]))
                data.append((r, reason))

    def stats(rows):
        a = Counter()
        b = Counter()
        c = Counter()
        below = 0
        for r, why in rows:
            if not why:
                below += 1
                c[r["estado"]] += 1
            else:
                a[why[0]] += 1
                b.update(why)
        assert len(rows) == sum(a.values()) + below
        return dict(total=len(rows), access=below, first=a, any=b, at73B=c)

    return {
        k: stats([(r, why) for r, why in data if f(r)])
        for k, f in {
            "cruces": lambda r: bool(r["T90_real"]),
            "6–7,5": lambda r: 0 < float(r["T90_real"] or 0) < 7.5,
            "7,5–9,5": lambda r: float(r["T90_real"] or 0) >= 7.5,
            "controles": lambda r: not r["T90_real"],
        }.items()
    }


def check_csv(rows, stats):
    for k, c in (("71", "71"), ("72B", "72B"), ("73", "73B")):
        d = stats[k]
        assert len(rows) == d["total"]
        assert sum(bool(r["T90_real"]) for r in rows) == d["crossings"]
        for field, key in (
            ("valida", "valid"),
            ("acierto", "hit"),
            ("fp", "fp"),
            ("prematura", "early"),
        ):
            assert sum(int(r[field + "_" + c]) for r in rows) == d[key]
        errors = [
            abs(float(r["T90_real"]) - float(r["t90_" + c]))
            for r in rows
            if r["valida_" + c] == "1"
        ]
        assert sum(v < 0.50 for v in errors) == d["hit"]
        if errors:
            assert abs(sum(errors) / len(errors) - d["mae"]) < 1e-10
    assert sum(int(r["fp_nuevo"]) for r in rows) == stats["newFP"]


def main(partial):
    verify()
    with ((ROOT if partial else HERE) / "ComparacionB.csv").open() as f:
        items = list(csv.DictReader(f))
    labels = {(r["cohorte"], r["serie"], r["id"]): r for r in items}
    assert len(items) == len(labels)
    groups = {
        "historico": ("historico",),
        "inicial": ("inicial",),
        "segunda": ("segunda",),
        "examen": ("examen",),
    }
    results = (
        read(ROOT / "previaB.json")
        if partial
        else read(HERE / "Confirmacion.json")["results"]
    )
    if not partial:
        groups["confirmacion"] = NEW
    audit = {}
    for name, keys in groups.items():
        rows = [r for r in items if r["cohorte"] in keys]
        g = results[name]
        check_csv([r for r in rows if r["serie"] != "reto"], g["combined"])
        for serie, values in g["groups"].items():
            check_csv([r for r in rows if r["serie"] == serie], values)
        if name != "historico":
            audit[name] = diagnose(labels, keys)
            print(name, audit[name]["cruces"], flush=True)
    assert all(
        r["t90_71"] in ("", r["t90_73B"])
        and (int(r["fp_73B"]) == int(r["fp_71"]) + int(r["fp_nuevo"]))
        for r in items
    )
    assert set(chain(*groups.values())) == {r["cohorte"] for r in items}
    save(
        (ROOT if partial else HERE) / "Acceso.json",
        dict(cohorts=audit, rows=len(items), retained=True),
    )


if __name__ == "__main__":
    main("--previa" in sys.argv)
