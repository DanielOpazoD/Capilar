"""Auditoría de resultados con Python estándar, sin PyTorch ni acceso a la nube."""

import csv, hashlib, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def sha(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def records(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def compare(rows, out):
    n = sum(bool(r["T"]) for r in rows)
    false = {}
    for k in ("77C", "78", "79"):
        a = out[k]
        err = []
        false[k] = set()
        for r in rows:
            v = r[k + "_seconds"]
            if r["77C_seconds"]:
                assert v == r["77C_seconds"] and r[k + "_at"] == r["77C_at"]
            if v:
                assert 0 < float(v) <= 10
            valid = bool(
                v
                and r["T"]
                and float(r[k + "_at"]) + 1e-7 >= float(r["T"]) + float(r["start"])
            )
            if valid:
                err.append(abs(float(v) - float(r["T"])))
            if v and not valid:
                false[k].add(r["key"])
            assert r[k + "_valid"] == str(valid)
            assert r[k + "_fp"] == str(r["key"] in false[k])
            assert r[k + "_hit"] == str(valid and err[-1] < 0.5)
        assert a["total"] == len(rows) and a["crossings"] == n
        assert a["controls"] == len(rows) - n and a["valid"] == len(err)
        assert a["fp"] == len(false[k])
        assert a["hit"] == sum(e < 0.5 for e in err)
        if n:
            assert math.isclose(a["coverage"], len(err) / n)
        if err:
            assert math.isclose(a["mae"], sum(err) / len(err))
            assert math.isclose(a["precision"], a["hit"] / len(err))
        else:
            assert a["mae"] is None and a["precision"] is None
    assert false["79"] - false["77C"] == set(out["newFP"])
    assert false["79"] - false["78"] == set(out["newVs78"])
    assert set(out["added"]) == {
        r["key"] for r in rows if r["79_seconds"] and not r["77C_seconds"]
    }


def inspect(rows, n, report):
    assert len(rows) == len({r["key"] for r in rows}) == n * 112 // 10
    assert len({r["seed"] for r in rows}) == n
    assert sum(bool(r["T"]) for r in rows) == 2 * n
    assert sum(r["name"] in ["examen", "replica"] for r in rows) == 6 * n
    s = [r for r in rows if float(r["T"] or 0) >= 6]
    assert len(s) == n
    compare(rows, report)
    compare(s, report["slow"])
    for lo, hi in ((0, 3), (3, 6), (6, 8), (8, 10)):
        compare(
            [r for r in rows if r["T"] and lo <= float(r["T"]) < hi],
            report["duration"][str(lo)],
        )
    for k in ("ref78", "reloj", "zonas", "camara", "mezcla"):
        obs = [r for r in rows if r["signal"] == "True"]
        err = [
            abs(float(r[k + "_med"]) - float(r["T"]))
            for r in s
            if r["signal"] == "True"
        ]
        score = sum(
            (
                float(r[k + "_p"])
                - bool(
                    r["T"]
                    and float(r["start"]) + float(r["T"]) <= float(r["onset"]) + 9.75
                )
            )
            ** 2
            for r in obs
        ) / len(obs)
        z = report["internal"][k]
        assert math.isclose(z["brier"], score) and math.isclose(
            z["mae"], sum(err) / len(err)
        )
        assert z["hit"] == sum(e < 0.5 for e in err)
    for r in rows:
        if r["reason"] == "adicional":
            assert float(r["confidence"]) > read("Politica")["cut"]
            assert math.isclose(float(r["79_at"]) - float(r["onset"]), 9.9)


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    for name, digest in read("Sello").items():
        if not name.startswith("../") or (ROOT / name).exists():
            assert sha(name) == digest, name
    cards = read("Entrenamiento")
    assert len(cards) == 27
    for i, c in enumerate(cards):
        assert c["index"] == i and sha(f"pesos/color{i}.npz") == c["sha256"]
        assert sha("red79.py") == c["model"] and sha("entrenar79.py") == c["program"]
    rows = records("Comparacion.csv")
    rep = records("Replica.csv")
    for r, n, label, check in [
        (rows, 200, "Resultados", "Relectura"),
        (rep, 100, "Replica", "RelecturaReplica"),
    ]:
        inspect(r, n, read(label))
        tests = read(check)
        assert len({a["key"] for a in tests}) == len(tests) >= 12
        assert all(abs(e) < 1 / 30 for a in tests for e in a["diff"].values())
        assert {
            a["key"]
            for a in r
            if a["reason"] == "adicional" and a["name"] in ("examen", "replica")
        } <= {a["key"] for a in tests if "79" in a["diff"]}
    inspect(rows + rep, 300, read("Conjunto"))
    assert max(read("Mascara").values()) < 1e-6
    print(
        "Comprobadas 27 redes, 300 manos, 3.360 registros, cifras, errores, activaciones y falsos por identidad."
    )


if __name__ == "__main__":
    main()
