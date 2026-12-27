"""Tabla por toma en español. Cada fila conserva el denominador de la evaluación."""

from pathlib import Path
import json, csv

ROOT = Path(__file__).resolve().parent
names = {"173": "Principal", "deriva": "Deriva", "estres": "Reto lento"}


def number(v):
    return "" if v is None else f"{v:.6f}".replace(".", ",")


def fields(r, k):
    e = r[k]
    if not e:
        return ["Sin cifra", "", "", ""]
    err = e["t90"] - r["T"] if r["T"] is not None else None
    if err is None or e["at"] + 1e-7 < r["start"] + r["T"]:
        status = "Falso positivo"
    elif abs(err) < 0.5:
        status = "Acierto"
    elif abs(err) < 1:
        status = "Error de 0,50 a <1 s"
    else:
        status = "Error ≥1 s"
    return [status, number(e["t90"]), number(err), number(e["onset"] - r["start"])]


def main():
    data = json.loads((ROOT / "Lecturas.json").read_text())
    cols = [
        "Grupo",
        "Mano simulada",
        "Toma",
        "Clave",
        "Desenlace",
        "T90 simulado (s)",
        "Factor de contraste del reto",
        "Seguimiento",
        "Vía 214",
        "Peso del 202",
        "Peso del 208",
        "Peso de un reloj",
        "Peso de especialistas",
    ]
    keys = ["178", "190", "196", "202", "208", "214"]
    with (ROOT / "Tomas.csv").open("w", encoding="utf-8-sig", newline="") as f:
        table = csv.writer(f, delimiter=";", lineterminator="\n")
        table.writerow(
            cols
            + [
                k + " · " + s
                for k in keys
                for s in [
                    "Resultado",
                    "T90 interno (s)",
                    "Error firmado (s)",
                    "Error de inicio (s)",
                ]
            ]
        )
        for r in data:
            row = [
                names[r["bank"]],
                r["seed"],
                r["slot"],
                r["key"],
                "Control" if r["T"] is None else "Cruce",
                number(r["T"]),
                number(r["contrast"]),
                "Sí" if r["idx"] is not None else "No",
                r["route214"],
                *[number(x) for x in r.get("weights", [None] * 4)],
            ]
            table.writerow(row + [field for k in keys for field in fields(r, k)])
    with (ROOT / "Tomas.csv").open(encoding="utf-8-sig") as f:
        rr = list(csv.DictReader(f, delimiter=";"))
    assert len(rr) == 1920
    stats = json.loads((ROOT / "Resultado.json").read_text())["sets"]["total"]
    for k in keys:
        results = [r[k + " · Resultado"] for r in rr]
        assert results.count("Acierto") == stats[k]["hit"]
        assert results.count("Falso positivo") == stats[k]["fp"]
        assert results.count("Error ≥1 s") == stats[k]["large"]

    online = json.loads((ROOT / "Secuencial.json").read_text())
    with (ROOT / "Cierres.csv").open("w", encoding="utf-8-sig", newline="") as f:
        table = csv.writer(f, delimiter=";", lineterminator="\n")
        table.writerow(
            ["Mano", "Clave", "T90 simulado (s)", "Perfil"]
            + [
                k + " · " + s
                for k in ["Fija", "Adaptativa"]
                for s in [
                    "Resultado",
                    "Fecha (s)",
                    "Error firmado (s)",
                    "Error inicio (s)",
                    "Instante de confirmación desde la retirada estimada (s)",
                ]
            ]
        )
        for r in online:
            row = [r["seed"], r["key"], number(r["T"]), "Sí" if r["profile"] else "No"]
            for k in ["fixed", "variable"]:
                row += fields(r, k) + [
                    number(r[k]["at"] - r[k]["onset"]) if r[k] else ""
                ]
            table.writerow(row)
    assert len(online) == 896


if __name__ == "__main__":
    main()
