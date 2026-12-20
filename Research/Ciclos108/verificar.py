"""Auditoría local y autónoma con Python estándar. Evita bibliotecas de aprendizaje."""

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "auditoria"))
from medir import audit, score


def read(p):
    return json.loads(p.read_text())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    used = set()
    keys = set()
    champion = 85
    register = []
    for k in (109, 110, 111, 113):
        d = ROOT / f"r{k}"
        if k < 113:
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
        assert len(hands) == (96 if k == 113 else 48)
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
                ("anchor", "85"),
                ("origin", "82B"),
            ]:
                assert t[j] == ("" if not r[i] else str(r[i]["t90"]))
            if k == 113 or champion == 85:
                assert r["base"] == r["anchor"]
        stats = audit(rows)
        stats["sha256"] = sha(d / "Lecturas.json")
        assert stats == read(d / "Pares.json")
        register.append(sha(d / "Pares.json"))
        if k < 113 and stats["pass"]:
            champion = k
        print(k, len(rows), stats["pass"], flush=True)
    assert len(used) == 240 and len(keys) == 2400
    verify_stress(used, keys, champion, "Reto", 96, 4)
    verify_stress(used, keys, champion, "Deriva", 48, 2)
    assert len(keys) == 3360 and len(used) == 384
    integrity = read(ROOT / "simulador/IntegridadGlobal.json")
    assert len(keys) == integrity["videos"] and integrity["distinctHashes"] == 3359
    from indistinguibles import check as twin

    twin()
    assert len(used) == integrity["hands"]
    replay = ROOT / "r113/RelecturaCompleta.json"
    if replay.exists():
        entries = read(replay)
        assert len(entries) == 960 and {m["key"] for m in entries} == {
            r["key"] for r in rows
        }
        assert all(not r["changes"] and r["maxT90"] < 1e-6 for r in entries)
        print("960 decisiones individuales coinciden con los lotes")
    assert read(ROOT / "r113/Dictamen.json")["cumple"] == decision()

    print("Confirmación de", champion, "verificada. Cuatro lotes disjuntos y 36 redes.")


def verify_stress(used, keys, champion, title, n, arms):
    out = ROOT / "r113"
    rr = read(out / f"Lecturas{title}.json")
    data = read(out / f"{title}.json")
    assert data["winner"] == champion
    assert len(rr) == n * arms * 2 and len({r["seed"] for r in rr}) == n
    assert not ({r["seed"] for r in rr} & used)
    assert len({r["key"] for r in rr} - keys) == n * arms * 2
    keys.update(r["key"] for r in rr)
    used.update(r["seed"] for r in rr)
    assert len(data["arms"]) == arms
    for name, part in list(data["arms"].items()) + [("total", data["globalStats"])]:
        rows = [r for r in rr if name == "total" or r["condition"] == name]
        assert len(rows) == (len(rr) if name == "total" else n * 2)
        fp = {}
        for method in ("origin", "base", "event"):
            metrics = part[method]
            z = [score(r, r[method]) for r in rows]
            fp[method] = {r["key"] for r, x in zip(rows, z) if x["fp"]}
            assert sum(x["valid"] for x in z) == metrics["valid"]
            assert sum(x["hit"] for x in z) == metrics["hit"]
            assert len(fp[method]) == metrics["fp"]
            errors = [x["error"] for x in z if x["valid"]]
            if errors:
                assert abs(metrics["mae"] - sum(errors) / len(errors)) < 1e-8
            else:
                assert metrics["mae"] is None
        assert set(part["new"]) == fp["event"] - fp["base"]
        assert set(part["newOrigin"]) == fp["event"] - fp["origin"]
    print(title, "y comparadores verificados")


def decision():
    folder = ROOT / "r113"
    main = read(folder / "Pares.json")
    z = main["global"]["all"]
    extra = [
        read(folder / f"{name}.json")["globalStats"] for name in ["Deriva", "Reto"]
    ]
    return (
        main["pass"]
        and z["event"]["coverage"] > z["base"]["coverage"]
        and all(not v["new"] and not v["newOrigin"] for v in extra)
    )


if __name__ == "__main__":
    check()
