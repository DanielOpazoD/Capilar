"""Verificar archivos, denominadores, errores y falsos por identidad con Python estándar."""

import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(n):
    return json.loads((ROOT / (n + ".json")).read_text())


def digest(n):
    return hashlib.sha256((ROOT / n).read_bytes()).hexdigest()


def verifyrr(rr, stats):
    fp = {}
    for k in ("79", "80C", "81"):
        z = stats[k]
        fp[k] = set()
        err = []
        truth = sum(bool(r["T"]) for r in rr)
        assert (
            z["total"] == len(rr)
            and z["crossings"] == truth
            and z["controls"] == len(rr) - truth
        )
        for r in rr:
            s = r[k + "_seconds"]
            ok = bool(
                s
                and r["T"]
                and float(r[k + "_at"]) + 1e-7 >= float(r["start"]) + float(r["T"])
            )
            if s:
                assert 0 < float(s) <= 10
                if ok:
                    err.append(abs(float(s) - float(r["T"])))
                else:
                    fp[k].add(r["key"])
            assert str(ok) == r[k + "_valid"]
            assert str(ok and err[-1] < 0.5) == r[k + "_hit"]
            assert str(r["key"] in fp[k]) == r[k + "_fp"]
            if r["80C_seconds"]:
                assert r["81_seconds"]
        assert (len(err), sum(e < 0.5 for e in err), len(fp[k])) == (
            z["valid"],
            z["hit"],
            z["fp"],
        )
        if err:
            assert math.isclose(sum(err) / len(err), z["mae"])
            assert math.isclose(z["precision"], z["hit"] / len(err))
        if truth:
            assert math.isclose(z["coverage"], len(err) / truth)
    assert fp["81"] - fp["80C"] == set(stats["newfp"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Activar las comprobaciones")
    for k, v in read("Sello").items():
        assert digest(k) == v, k
    cards = read("Entrenamiento")
    assert len(cards) == 12 and len({c["input"] for c in cards}) == 1
    for i, c in enumerate(cards):
        assert (
            c["index"] == i
            and c["family"] == i // 3
            and c["sha256"] == digest("pesos/color%d.npz" % i)
        )
        assert c["model"] == digest("red81.py") and c["program"] == digest(
            "entrenar81.py"
        )
    rows = list(csv.DictReader((ROOT / "Comparacion.csv").open()))
    t = read("Resultados")
    assert (
        len({r["key"] for r in rows}) == len(rows) == 864
        and len({r["seed"] for r in rows}) == 144
    )
    main = [r for r in rows if r["group"] != "inversion"]
    assert len(main) == 720
    verifyrr(main, t["main"])
    verifyrr([r for r in main if float(r["T"] or 0) >= 6], t["slow"])
    for g in ("prueba", "testigo", "inversion"):
        verifyrr([r for r in rows if r["group"] == g], t[g])
    assert {r["key"] for r in rows if r["81_seconds"]} <= {
        a["key"] for a in read("Relectura")
    }
    pairs = read("diagnostico/Rebote")
    expected = {r["key"]: r for r in main if r["81_valid"] == "True"
                and r["mode"] == "rebote" and float(r["T"]) >= 6}
    assert len(pairs) == len(expected) == 5
    assert {p["key"] for p in pairs} == set(expected)
    assert sum(p["without"] is None for p in pairs) == 3
    for p in pairs:
        r = expected[p["key"]]
        assert p["T"] == float(r["T"]) and p["original"] == float(r["81_seconds"])
        assert p["frames"] == round(float(r["start"]) * 30) + int(p["T"] * 30) + 1
    assert read("Nube")["verified"] and read("Nube")["networks"] == len(cards)
    swap = read("diagnostico/Intercambio")
    assert swap["original"] == t["main"]["81"]
    assert swap["twin"]["hit"] == 14 and swap["reverse"]["hit"] == 13
    for k, record in read("diagnostico/Ablacion").items():
        expected = {"base": (25, 20, 0), "auxiliar": (32, 26, 1),
                    "interno": (29, 23, 0), "directo": (30, 23, 0)}
        assert tuple(record["main"][m] for m in ("valid", "hit", "fp")) == expected[k]
        assert record["main"]["controls"] == 480 and record["slow"]["crossings"] == 120
    print("12 redes, 720 videos principales y 144 de desafío verificados")
