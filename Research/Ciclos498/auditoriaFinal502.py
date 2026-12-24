"""Procedencia y balance de ganancias y errores, incluidos avisos en el lado incorrecto."""

from hashlib import sha256
import csv, json
from collections import Counter
from rutas502 import HERE
from metricas502 import mark, criteria, groups, overview
from evaluar502 import ARCHIVE, SIGNALS, check, label
import lector502


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def change(r):
    a, b = [mark(r, r[k]) for k in ["496", "502"]]
    if b["fp"] and not a["fp"]:
        return "FP nuevo"
    if a["fp"]:
        return "FP conservado" if b["fp"] else "FP eliminado"
    if b["wrong"] > a["wrong"]:
        return "error de lado nuevo"
    if a["useful"] > b["useful"]:
        return "acierto perdido"
    if b["useful"] > a["useful"]:
        return "acierto recuperado" if r["496"] else "nueva respuesta útil"
    if a["wrong"]:
        return "error de lado conservado" if b["wrong"] else "error de lado eliminado"
    if r["496"] != r["502"]:
        return "ajuste de cifra"
    if r["502"]:
        return "sin cambio" if a["useful"] else "error de cifra conservado"
    return "abstención"


def audit(rows):
    records = []
    for r in rows:
        d = change(r)
        if d in ("sin cambio", "abstención"):
            continue
        records.append(
            dict(
                serie=r["tag"],
                mano=r["seed"],
                id=r["key"],
                caso=r["case"],
                crf=r["crf"],
                T90=r["T"],
                lector496=label(r["496"]),
                lector502=label(r["502"]),
                resultado=d,
                motivo=r["reason502"],
                observacion=r["residual"]["reason"],
            )
        )
    with (HERE / "Revision502.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)
    out = {}
    for name, sub in groups(rows).items():
        if name not in (
            "total",
            "objetivo",
            "resto",
            "control",
            "adyacentes",
            "posteriores",
        ):
            continue
        hands = Counter()
        for r in sub:
            hands[r["seed"]] += (
                mark(r, r["502"])["useful"] - mark(r, r["496"])["useful"]
            )
        out[name] = dict(
            changes=dict(Counter(map(change, sub))),
            reasons=dict(Counter(r["reason502"] for r in sub if r["496"] != r["502"])),
            rejects=dict(Counter(r["reason502"] for r in sub if not r["502"])),
            losses=[
                r["key"]
                for r in sub
                if mark(r, r["496"])["useful"] > mark(r, r["502"])["useful"]
            ],
            newFP=[
                r["key"]
                for r in sub
                if mark(r, r["502"])["fp"] > mark(r, r["496"])["fp"]
            ],
            newWrong=[
                r["key"]
                for r in sub
                if mark(r, r["502"])["wrong"] > mark(r, r["496"])["wrong"]
            ],
            hands=dict(
                up=sum(v > 0 for v in hands.values()),
                down=sum(v < 0 for v in hands.values()),
                same=sum(v == 0 for v in hands.values()),
            ),
        )
    return out


def main():
    lector502.verify(True)
    rows = list(map(json.loads, ARCHIVE.read_text().splitlines()))
    check(rows)
    parsed = json.loads((HERE / "Resultados502.json").read_text())
    for name, sub in groups(rows).items():
        for k in ("496", "502"):
            assert overview(sub, k) == parsed["groups"][name][k]
    gates = criteria(parsed["groups"])
    assert gates == parsed["criteria"] and all(gates.values()) == parsed["passed"]
    changeList = audit(rows)
    checks = {
        f.name: digest(f)
        for f in [
            ARCHIVE,
            SIGNALS,
            lector502.SEAL,
            *[
                HERE / f
                for f in (
                    "Resultados502.json",
                    "Comparacion502.csv",
                    "Revision502.csv",
                    "Paridad502.json",
                    "Auditoria502.json",
                    "HuellaBanco502.json",
                    "Colisiones502.json",
                )
            ],
        ]
    }
    data = dict(
        reference="502" if all(gates.values()) else "496",
        criteria=gates,
        details=changeList,
        hashes=checks,
    )
    (HERE / "Referencia502.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    )
    print("Referencia experimental", data["reference"])
    for name in ["total", "objetivo", "resto"]:
        print(name, changeList[name]["hands"], changeList[name]["changes"])


if __name__ == "__main__":
    main()
