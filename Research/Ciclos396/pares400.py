"""Límites por pares de películas. Ejecutar tras cerrar la evaluación de 400."""

import csv
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
READERS = ("anterior", "referencia", "final")
TIMES = ("hastaT90", "hastaMedioSegundoDespues", "masTarde", "identicos")
PREFIXES = {
    "T90": ("sameThroughT90", None),
    "T90+0.5": ("sameThroughT90Half", None),
    "8.00": ("sameThrough8", 8),
    "9.90": ("sameThroughWindow", 9.9),
    "pelicula": ("sameMovie", 10),
}


def moment(p):
    i = p["firstDifferentFrame"]
    t = round(p["T"] * 30)
    assert i is None or 0 <= i <= 300
    for field, at in (
        ("sameThroughT90", t),
        ("sameThroughT90Half", t + 15),
        ("sameThrough8", 240),
        ("sameThroughWindow", 297),
        ("sameMovie", 300),
    ):
        assert p[field] == (i is None or i > at)
    if i is None:
        return TIMES[3]
    return TIMES[0] if i <= t else TIMES[1] if i <= t + 15 else TIMES[2]


def bounds(pairs):
    result = {}
    for name, (k, deadline) in PREFIXES.items():
        eligible = [p for p in pairs if deadline is None or p["T"] <= deadline]
        result[name] = {
            "indistinguibles": sum(p[k] for p in pairs),
            "paresDiferentes": sum(not p[k] for p in pairs),
            "yaCruzo": len(eligible),
            "techoConCruce": sum(not p[k] for p in eligible),
        }
    return result


def answers(rows, k, mark):
    a = Counter()
    for r in rows:
        s = mark(r, k)
        if not s:
            a["abstencion"] += 1
        elif s.get("useful"):
            a["correcta"] += 1
        else:
            a["erronea"] += 1
        for field in ("fp", "early", "over", "under", "ambig", "joint"):
            a[field] += s.get(field, 0)
    assert a["correcta"] + a["erronea"] + a["abstencion"] == len(rows)
    return {
        f: a[f]
        for f in (
            "correcta",
            "erronea",
            "abstencion",
            "fp",
            "early",
            "over",
            "under",
            "ambig",
            "joint",
        )
    }


def tally(pairs, index, mark):
    result = {"pares": len(pairs), "manos": len({p["seed"] for p in pairs})}
    for k in READERS:
        pos = answers([index[p["key"]] for p in pairs], k, mark)
        neg = answers([index[p["control"]] for p in pairs], k, mark)
        assert neg["fp"] == neg["erronea"] and not neg["correcta"]
        result[k] = dict(pos, falsasEnDetenidas=neg["fp"])
    return result


def output(r, k):
    return {
        f: float(r[k + "_" + f]) if r[k + "_" + f] else None
        for f in ("side", "t", "at")
    }


def identical_output(a, b):
    for k in ("side", "t", "at"):
        if (a[k] is None) != (b[k] is None):
            return False
        if abs((a[k] or 0) - (b[k] or 0)) >= 1e-4:
            return False
    return True


def audit(rows, physical, proof, mark):
    from hashlib import sha256

    index = {r["key"]: r for r in rows}
    assert len(index) == len(rows) == 960
    pairs = physical["pairs"]
    assert len(pairs) == 384
    seen, same = set(), []
    for p in pairs:
        a, b = index[p["key"]], index[p["control"]]
        assert a["case"] == "llega" and b["case"] == "detenida" and not b["T"]
        assert (
            abs(float(a["T"]) - p["T"]) < 1e-6
            and abs(float(b["limit"]) - p["limit"]) < 1e-6
        )
        for f in ("seed", "family", "crf", "light", "motion"):
            assert a[f] == b[f] == str(p[f])
        assert a["tag"] == b["tag"] and a["start"] == b["start"]
        assert (a["sha"] == b["sha"]) == p["sameFile"]
        seen.update((p["key"], p["control"]))
        if p["sameMovie"]:
            item = {
                k: p[k] for k in ("seed", "key", "control", "T", "limit", "sameFile")
            }
            for k in READERS:
                x, y = output(a, k), output(b, k)
                item[k] = {
                    "llega": x,
                    "detenida": y,
                    "coinciden": identical_output(x, y),
                }
            same.append(item)
    assert len(seen) == 768 and len(same) == 7
    assert sum(p["sameFile"] for p in same) == 6
    # Ordenar como el manifiesto del banco para detectar mezclas de archivos.
    from banco400 import factors
    from pruebas400b import CASES, check

    check(rows)

    def ordinal(r):
        seed = int(r["seed"])
        return (
            seed,
            CASES.index((r["family"], r["case"])),
            factors(seed).index((r["light"], int(r["motion"]), int(r["crf"]))),
        )

    identities = [r["key"] + r["sha"] for r in sorted(rows, key=ordinal)]
    assert (
        len(identities) == 960
        and sha256("".join(identities).encode()).hexdigest() == proof
    )
    null = [r for r in rows if r["key"] not in seen]
    assert len(null) == 192 and all(not r["T"] and r["case"] == "nula" for r in null)
    result = {
        "identicos": same,
        "coincidenTodos": all(p[k]["coinciden"] for p in same for k in READERS),
        "falsasEnNulas": {k: answers(null, k, mark)["fp"] for k in READERS},
    }
    for name, pp in (
        ("total", pairs),
        ("target", [p for p in pairs if p["T"] < 8]),
        ("late", [p for p in pairs if p["T"] >= 8]),
    ):
        result[name] = {
            "limites": bounds(pp),
            "respuestas": tally(pp, index, mark),
            "porPrimeraDiferencia": {
                m: tally([p for p in pp if moment(p) == m], index, mark) for m in TIMES
            },
        }
    return result


def main():
    from metricas400 import mark

    with (HERE / "Evaluacion400.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    physical = json.loads((HERE / "Pixeles400b.json").read_text())
    proof = json.loads((HERE / "Banco400b.json").read_text())["proof"]
    result = audit(rows, physical, proof, mark)
    (HERE / "Pares400.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    assert result["coincidenTodos"], "Salidas discordantes con píxeles idénticos"
    print("Pares idénticos", len(result["identicos"]))
    print(result["total"]["respuestas"])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren comprobaciones")
    main()
