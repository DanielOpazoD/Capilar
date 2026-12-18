"""Reconstruir la extensión 76B sobre el CSV de 76 y auditar ambos con Python estándar."""

import csv
import hashlib
import json
import math
from collections import Counter, defaultdict

from verificar76 import ROOT
from verificar76 import main as verify_first

VERSIONS = ("74B", "75C", "76", "76B")


def load(name):
    return json.loads((ROOT / name).read_text())


def identity(r):
    return (r["group"], r["name"], r["key"])


def key(r):
    if r["name"] in ("reto", "temprana"):
        return r["name"]
    return "ordinarios"


def audit(rows, method):
    valid = []
    n = fp = hit = early = t = 0
    for r in rows:
        n += 1
        if r["T"]:
            t += 1
        tm = r[method + "_seconds"]
        at = r["atB"] if method == "76B" else r["at"]
        ok = bool(
            tm and r["T"] and float(at) + 1e-7 >= float(r["start"]) + float(r["T"])
        )
        false = bool(tm and not ok)
        correct = False
        if ok:
            delta = abs(float(tm) - float(r["T"]))
            assert math.isclose(delta, float(r[method + "_error"]), abs_tol=1.0e-9)
            valid.append(delta)
            correct = delta < 0.50
            hit += int(correct)
        assert r[method + "_valid"] == str(ok) and r[method + "_fp"] == str(false)
        assert r[method + "_hit"] == str(correct)
        fp += int(false)
        early += int(false and bool(r["T"]))
    return dict(
        total=n,
        crossings=t,
        controls=n - t,
        valid=len(valid),
        hit=hit,
        fp=fp,
        early=early,
        precision=hit / len(valid) if valid else None,
        coverage=len(valid) / t if t else None,
        mae=sum(valid) / len(valid) if valid else None,
    )


def merge():
    study = load("ResultadosB.json")
    assert (
        hashlib.sha256((ROOT / "PoliticaB.json").read_bytes()).hexdigest()
        == study["policy"]
    )
    supplement = {}
    with (ROOT / "ComparacionB.csv").open() as f:
        for r in csv.DictReader(f):
            assert identity(r) not in supplement
            supplement[identity(r)] = r
    with (ROOT / "Comparacion.csv").open() as f:
        for r in csv.DictReader(f):
            k = identity(r)
            if k in supplement:
                s = supplement.pop(k)
                assert s["variant"] and not r["76_seconds"] and s["76B_seconds"]
                assert all(
                    r[h] == s[h]
                    for h in ("T", "start", "seed", "75C_seconds", "76_seconds")
                )
                yield s
            else:
                r.update(
                    {"76B_" + k[3:]: v for k, v in r.items() if k.startswith("76_")}
                )
                r.update(atB=r["at"], variant="")
                yield r
    assert len(supplement) == 1344
    for r in supplement.values():
        assert r["group"] == "extra76"
        if r["76_seconds"]:
            assert r["76B_seconds"] == r["76_seconds"] and r["atB"] == r["at"]
        yield r


def main():
    verify_first()
    report = load("ResultadosB.json")
    records = defaultdict(list)
    ids = set()
    new = []
    for r in merge():
        g = r["group"]
        assert identity(r) not in ids
        ids.add(identity(r))
        records[g, key(r)].append(r)
        if g in ("prueba76", "replica76", "extra76"):
            new.append(r)
    assert len(ids) == 44320
    assert len(new) == 4928 and len({r["seed"] for r in new}) == 440
    for (g, k), items in records.items():
        for m in VERSIONS:
            ref = report["groups"][g][k][m]
            for label, v in audit(items, m).items():
                assert ref[label] == v or math.isclose(ref[label], v, abs_tol=1.0e-9), (
                    g,
                    k,
                    m,
                    label,
                )
    data = sum(records.values(), [])
    assert len(data) == 44320
    for r in data:
        if r["76B_fp"] == "True":
            assert all(r[m + "_fp"] == "True" for m in VERSIONS)
    report_76 = load("Resultados.json")
    cuts = {
        "archivo": data,
        "tres pruebas": [r for r in new if key(r) == "ordinarios"],
        "luz": [r for r in new if key(r) != "ordinarios"],
    }
    for a, b in ((0, 3), (3, 6), (6, 8), (8, 10)):
        cuts[f"{a}-{b}"] = [r for r in new if r["T"] and a <= float(r["T"]) < b]
    for v in ("True", "False"):
        cuts["guantes " + v] = [r for r in cuts["tres pruebas"] if r["glove"] == v]
    out = {k: {m: audit(v, m) for m in VERSIONS} for k, v in cuts.items()}
    out["primaryRejected"] = dict(
        Counter(r["why"] for r in new if r["T"] and not r["76_seconds"])
    )
    out["newFP"] = len(report["newFP"])
    out["primaryPassed"] = report_76["passed"]
    out["secondaryPassed"] = report["passed"]
    dst = ROOT / "Balance.json"
    if dst.exists():
        assert load("Balance.json") == out
    else:
        dst.write_text(
            json.dumps(out, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
        )
    print(len(ids), "registros. Reproducción correcta.")
    for k in ("archivo", "tres pruebas", "luz"):
        print(
            k,
            [
                (m, out[k][m]["valid"], out[k][m]["hit"], out[k][m]["fp"])
                for m in VERSIONS
            ],
        )


if __name__ == "__main__":
    main()
