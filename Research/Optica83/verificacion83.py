"""Recontar el examen a partir de los registros. Python estándar, sin pesos previos."""

import csv, hashlib, json, sys
from pathlib import Path
from auditoria.revisar import audit
from auditoria.pares82 import score

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / (name + ".json")).read_text())


def results(a, d):
    g = a["global"]
    checks = {}
    for group in ["all", "slow"]:
        p = g[group]
        b, h = p["82B"], p["83"]
        checks[group + "Coverage"] = h["valid"] > b["valid"]
        checks[group + "Hits"] = h["hit"] > b["hit"]
        checks[group + "MAE"] = (
            None not in (h["mae"], b["mae"]) and h["mae"] <= b["mae"]
        )
        checks[group + "Precision"] = (
            None not in (h["precision"], b["precision"])
            and h["precision"] >= b["precision"]
        )
    z = g["paired"]
    checks.update(
        allPairs=z["total"]["83"]["bothHit"] >= z["total"]["82B"]["bothHit"],
        slowPairs=z["slow"]["83"]["bothHit"] > z["slow"]["82B"]["bothHit"],
        noNewFP=not a["newFPs"],
        noNewFPChallenge=not d["83"]["newFPs"],
    )
    return dict(
        decision=checks,
        passed=all(checks.values()),
        newFPs=a["newFPs"],
        sharedFPs=a["sharedFPs"],
        challengeNewFPs=d["83"]["newFPs"],
        onlineNewFPs=a["onlineNewFPs"],
        metrics={
            k: {j: g[k][j] for j in ("82B", "83", "online")} for k in ("all", "slow")
        },
    )


def verify_csv(rows, name):
    with (HERE / (name + ".csv")).open() as f:
        table = list(csv.DictReader(f))
    assert len(rows) == len(table)
    for r, a in zip(rows, table):
        assert a["clave"] == r["key"]
        for i, k in enumerate(["base", "event", "online"]):
            tag = ("82B", "83", "prefijo")[i]
            z = score(r, r[k])
            assert a[tag + "_T90"] == ("" if z["t"] is None else str(z["t"]))
            assert a[tag + "_falso"] == str(z["fp"]) and a[tag + "_acierto"] == str(
                z["hit"]
            )


def verify():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    for name, digest in read("Sello").items():
        if name.startswith("../"):
            continue
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name
    rr, extra = read("Lecturas"), read("Reto")
    assert (
        len(rr) == 960
        and len(extra) == 144
        and len({r["key"] for r in rr + extra}) == 1104
    )
    verify_csv(rr, "Comparacion")
    verify_csv(extra, "Desafio")
    from recontar83 import analyze

    slow = read("Lentos")
    assert len({r["key"] for r in rr + extra + slow}) == 1680
    verify_csv(slow, "Lentos")
    assert analyze(slow) == read("Replica")
    report = audit(rr, 48)
    assert report == read("auditoria/Pares")
    challenge = read("Desafio")
    for name, k in [("82B", "base"), ("83", "event"), ("online", "online")]:
        assert [
            r["key"]
            for r in extra
            if score(r, r[k])["fp"] and not score(r, r["base"])["fp"]
        ] == challenge[name]["newFPs"]
        for j, label in enumerate(["limpio", "brillo", "optico"]):
            a = [score(r, r[k]) for r in extra[2 * j :: 6]]
            b = [score(r, r[k]) for r in extra[2 * j + 1 :: 6]]
            assert challenge[name][label] == dict(
                n=24,
                valid=sum(x["valid"] for x in a),
                hits=sum(x["hit"] for x in a),
                early=sum(x["early"] for x in a),
                false=sum(x["fp"] for x in b),
            )
    assert results(report, challenge) == read("Resultados")
    print(
        "Verificados los archivos locales del sello, 1.680 lecturas, tres CSV, las comparaciones y el criterio de avance."
    )


if __name__ == "__main__":
    if "--crear" in sys.argv:
        data = results(read("auditoria/Pares"), read("Desafio"))
        (HERE / "Resultados.json").write_text(
            json.dumps(data, indent=1, allow_nan=False) + "\n"
        )
        print(data["decision"])
    else:
        verify()
