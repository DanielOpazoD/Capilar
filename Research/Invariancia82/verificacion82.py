"""Auditar el paquete descargado con la biblioteca estándar de Python."""

import csv
import hashlib
import json
from pathlib import Path
from auditoria.pares import audit, score

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


def digest(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def verify():
    if not __debug__:
        raise RuntimeError("No usar python -O")
    for file, h in read("Sello.json").items():
        assert digest(file) == h, file
    initial = read("SelloInicial.json")
    updated = read("Sello.json")
    assert initial.keys() == updated.keys()
    assert [k for k in initial if initial[k] != updated[k]] == ["evaluar82.py"]
    restored = (
        (ROOT / "evaluar82.py")
        .read_text()
        .replace(
            'assert report["global"]["slow"]["81"]["crossings"] == report["global"]["slow"]["82"]["crossings"] == 160',
            'assert report["global"]["slow"]["crossings"] == 160',
        )
    )
    assert hashlib.sha256(restored.encode()).hexdigest() == initial["evaluar82.py"]
    cards = read("Entrenamiento.json")
    assert len(cards) == 12 and len({c["input"] for c in cards}) == 1
    for i, c in enumerate(cards):
        assert (
            c["index"] == i
            and c["family"] == i // 3
            and c["steps"] >= c["selected"] > 0
        )
        assert c["sha256"] == digest(f"pesos/color{i}.npz")
        assert c["program"] == digest("entrenar82.py") and c["model"] == digest(
            "red82.py"
        )
        assert c["invariant"] == bool((i // 3) % 2) and c["specialist"] == (i >= 6)
    assert read("Nube.json")["verified"]
    data = read("Lecturas.json")
    assert len(data) == 1200
    assert {r["seed"] for r in data} == set(range(3690001, 3690061)) | set(
        range(3691001, 3691061)
    )
    a = audit(data)
    assert a == read("auditoria/Pares.json")
    assert (
        a["global"]["slow"]["81"]["crossings"] == 160
        and a["global"]["all"]["81"]["controls"] == 720
    )
    challenge = read("Reto.json")
    assert len(challenge) == 144 and {r["seed"] for r in challenge} == set(
        range(3700001, 3700025)
    )
    assert len({r["key"] for r in data + challenge}) == 1344
    summary = read("Desafio.json")
    for label, k in [("81", "base"), ("82", "event")]:
        for j, g in enumerate(["limpio", "brillo", "optico"]):
            subset = [r for r in challenge if r["slot"] // 2 == j]
            assert len(subset) == 48
            u = [score(r, r[k]) for r in subset]
            ex = summary[label][g]
            assert ex["hits"] == sum(z["hit"] for z in u)
            assert ex["valid"] == sum(z["valid"] for z in u)
            assert ex["false"] + ex["early"] == sum(z["fp"] for z in u)
        assert summary[label]["allThree"] == sum(
            all(score(r, r[k])["hit"] for r in challenge[j : j + 6 : 2])
            for j in range(0, 144, 6)
        )
    assert summary["newFPs"] == [
        r["key"]
        for r in challenge
        if score(r, r["event"])["fp"] and not score(r, r["base"])["fp"]
    ]
    reread = read("Relectura.json")
    assert {r["key"] for r in data + challenge if r["base"] or r["event"]} <= {
        r["key"] for r in reread
    }
    assert max(r["maxDifference"] for r in reread) <= 1 / 30
    for file, rows in [("Comparacion.csv", data), ("Desafio.csv", challenge)]:
        with (ROOT / file).open() as f:
            lines = list(csv.DictReader(f))
            assert len(lines) == len(rows)
            for line, r in zip(lines, rows):
                assert line["key"] == r["key"]
                for label, key in [("81", "base"), ("82", "event")]:
                    s = score(r, r[key])
                    for name in ("hit", "fp", "early", "valid"):
                        assert line[label + "_" + name] == str(s[name])
                    assert line[label + "_t90"] == (
                        "" if s["t"] is None else str(s["t"])
                    )
    from replica.resumen import evaluate

    assert evaluate() == read("replica/Resultados.json")
    b = read("replica/Lecturas.json")
    extra = read("replica/Relectura.json")
    assert {r["key"] for r in b if r["adjusted"]} <= {r["key"] for r in extra}
    assert max(r["maxDifference"] for r in extra) <= 1 / 30
    assert len({r["key"] for r in b + challenge + data}) == 1920
    print("12 redes y 1.920 lecturas verificadas. Auditoría agrupada recalculada.")


if __name__ == "__main__":
    verify()
