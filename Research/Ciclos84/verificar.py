"""Auditoría local y autónoma con Python estándar. Evita bibliotecas de aprendizaje."""

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "auditoria"))
from medir import audit


def read(p):
    return json.loads(p.read_text())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    used = set()
    keys = set()
    champion = 82
    register = []
    for k in range(84, 90):
        d = ROOT / f"r{k}"
        if k < 89:
            assert read(d / "Politica.json")["previous"] == champion
            for p, digest in read(d / "Sello.json").items():
                assert sha(ROOT / p) == digest, p
            assert len(read(d / "Entrenamiento.json")) == 12
            for i, card in enumerate(read(d / "Entrenamiento.json")):
                assert card["index"] == i and card["sha256"] == sha(
                    d / f"pesos/color{i}.npz"
                )
                assert card["input"] == read(d / "Banco.json")["sha"]
                assert card["program"] == sha(d / f"entrenar{k}.py") and card[
                    "model"
                ] == sha(d / f"red{k}.py")
        else:
            assert read(d / "Cierre.json") == dict(champion=champion, results=register)
        rows = read(d / "Lecturas.json")
        hands = {r["seed"] for r in rows}
        assert len(hands) == (96 if k == 89 else 48)
        assert not used & hands
        used.update(hands)
        with (d / "Comparacion.csv").open() as f:
            table = list(csv.DictReader(f))
        assert len(rows) == len(table)
        for r, t in zip(rows, table):
            assert r["key"] not in keys
            keys.add(r["key"])
            assert t["mano"] == str(r["seed"]) and int(t["variante"]) == r["slot"]
            for i, j in [
                ("event", "nuevo"),
                ("base", "previo"),
                ("anchor", "83"),
                ("origin", "82B"),
            ]:
                assert t[j] == ("" if not r[i] else str(r[i]["t90"]))
            if k == 89 or champion == 82:
                assert r["base"] == r["origin"]
        stats = audit(rows)
        stats["sha256"] = sha(d / "Lecturas.json")
        assert stats == read(d / "Pares.json")
        register.append(sha(d / "Pares.json"))
        if k < 89 and stats["pass"]:
            champion = k
        print(k, len(rows), stats["pass"], flush=True)
    assert len(used) == 336 and len(keys) == 3360
    print("Confirmación de", champion, "verificada. Seis lotes disjuntos y 60 redes.")


if __name__ == "__main__":
    check()
