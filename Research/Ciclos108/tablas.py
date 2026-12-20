"""Resumen reproducible desde los resultados firmados por huella."""

import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(file):
    return json.loads((ROOT / file).read_text())


def f(x, n=3):
    return "—" if x is None else f"{x:.{n}f}".replace(".", ",")


def pct(x):
    return (
        "—"
        if x is None
        else str(
            Decimal(str(x * 100)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        ).replace(".", ",")
        + " %"
    )


def grid(cols, rows):
    def line(c):
        return "| " + " | ".join(str(v) for v in c) + " |"

    return "\n".join(
        [
            line(cols),
            line(["---"] + ["---:"] * (len(cols) - 1)),
            *[line(row) for row in rows],
        ]
    )


def measures(m):
    return [
        f"{m['valid']}/{m['crossings']}",
        pct(m["coverage"]),
        f"{m['hit']}/{m['valid']}",
        pct(m["precision"]),
        pct(m["yield_hits"]),
        f(m["mae"]),
        m["fp"],
    ]


def main():
    full = {k: read(f"r{k}/Pares.json") for k in (109, 110, 111, 113)}
    final = full[113]["global"]
    text = [
        "# Tablas de rendimiento · Capilar 108–112",
        "Todas las mediciones son simuladas. Se exigen menos de 0,50 s de error. La precisión usa las cifras válidas como denominador. El rendimiento útil usa todas las recuperaciones, incluidas las abstenciones. Los errores se expresan en segundos. Un falso es un anuncio en un control o antes del cruce verdadero.",
        "## Ensayos sucesivos",
        "Cada pareja de filas usa las mismas manos. Cada lote tiene manos diferentes. La confirmación 113 contrasta la elección cerrada con la referencia 85.",
    ]
    headings = [
        "Lector",
        "Cifras/cruces",
        "Cobertura",
        "Aciertos/cifras",
        "Precisión",
        "Rendimiento útil",
        "Error absoluto medio",
        "Falsos",
    ]
    table = []
    for k, d in full.items():
        p = read(f"r{k}/Politica.json")["previous"] if k != 113 else 85
        q = k if k != 113 else read("r113/Cierre.json")["champion"]
        for key, name, label in [("base", p, "inicio"), ("event", q, "final")]:
            table.append(
                [f"{k} · {label} · {name}", *measures(d["global"]["all"][key])]
            )
    text.extend(
        [
            grid(headings, table),
            "## Por duración en la confirmación",
            "Los falsos de controles sin fecha se cuentan en el total. No se asignan a bandas de T90.",
        ]
    )
    table = []
    for group, label in zip(
        final["bands"].values(), ["<3", "3 a <4", "4 a <6", "6 a <8", "8 a 10"]
    ):
        for key, title in [("base", "85"), ("event", "elegido")]:
            table.append([label + " s · " + title, *measures(group[key])])
    text.append(grid(headings, table))
    text.append("## Diferencias frente a 85 en confirmación")
    text.append(
        "Intervalos descriptivos del 95 % por remuestreo de 96 manos con 10.000 repeticiones. Las diferencias de cobertura, precisión y rendimiento están en puntos porcentuales."
    )
    table = []
    for group in ("all", "slow"):
        a = final[group]
        for k, n in [
            ("coverage", "Cobertura"),
            ("precision", "Precisión"),
            ("yield_hits", "Rendimiento útil"),
            ("mae", "Error medio (s)"),
        ]:
            fac = 1 if k == "mae" else 100
            table.append(
                [
                    ("Total" if group == "all" else "Desde 6 s") + " · " + n,
                    *[
                        f(v * fac, 3 if fac == 1 else 2) if v is not None else "—"
                        for v in [a["delta"][k], *a["ci"][k]]
                    ],
                ]
            )
    text.extend(
        [
            grid(
                ["Comparación", "Cambio", "Límite inferior", "Límite superior"], table
            ),
            "## Pruebas de iluminación y movimiento",
        ]
    )
    table = []
    for test in ["Reto", "Deriva"]:
        data = read(f"r113/{test}.json")
        for name, c in data["arms"].items():

            def pair(k, fn=str):
                return " → ".join(fn(c[j][k]) for j in ["base", "event"])

            table.append(
                [
                    name,
                    pair("valid"),
                    pair("hit"),
                    pair("mae", f),
                    pair("fp"),
                    len(c["new"]),
                ]
            )
    text.extend(
        [
            grid(
                [
                    "Condición · 85 → elegido",
                    "Cifras",
                    "Aciertos",
                    "Error",
                    "Falsos",
                    "Falsos nuevos",
                ],
                table,
            ),
            "## Comparación posterior al cierre",
            "Se muestran las propuestas originales incluso cuando se bloquearon. Las filas sin veto conservan los cortes históricos y el lector anterior efectivo. No se elige otro ganador con estos resultados.",
        ]
    )
    table = []
    for bank, val in read("r113/Sombras.json").items():
        for name, row in val["stats"].items():
            m = row["all"]
            table.append(
                [
                    str(bank) + " · " + name.replace("_sin_veto", " sin veto"),
                    m["valid"],
                    m["hit"],
                    f(m["mae"]),
                    m["fp"],
                    len(m["newFP"]),
                ]
            )
    text.append(
        grid(
            [
                "Examen y lector",
                "Cifras",
                "Aciertos",
                "Error",
                "Falsos",
                "Nuevos frente a 85",
            ],
            table,
        )
    )
    text.extend(
        [
            "## Qué aprendieron las familias de redes",
            "En los perfiles de confirmación se comparan tres réplicas por arquitectura. La fecha directa incluye incluso casos en que el lector se abstendría. Un voto interno mayor de 0,5 en un control no implica que se haya anunciado una cifra. El error de color y el de gradiente espacial se expresan en niveles de 0 a 255. El gradiente resume el contraste frente a la media del pulpejo.",
        ]
    )
    table = []
    for k, names in [
        (109, ["Halo", "Falange", "Mixta", "Mixta con residuo"]),
        (110, ["Sin vecinos", "Completo", "Permutado", "Anatómico"]),
        (111, ["Base", "Residuo", "Atenuación", "Ambos"]),
    ]:
        data = read(f"r113/Contraste{k}.json")
        for name, m in zip(names + ["Conjunto"], data["families"] + [data["total"]]):
            table.append(
                [
                    f"{k} · " + name,
                    *[
                        f(m[j])
                        for j in [
                            "colorMAE",
                            "gradientMAE",
                            "dateMAE",
                            "slowMAE",
                            "brier",
                        ]
                    ],
                    m["falseVotes"],
                ]
            )
    text.append(
        grid(
            [
                "Modelo",
                "Color",
                "Gradiente",
                "Fecha",
                "Desde 6 s",
                "Brier final",
                "Votos en controles",
            ],
            table,
        )
    )
    text.extend(
        [
            "## Sensibilidad al recorte del rojo",
            "Se usaron 382 recuperaciones y 572 controles históricos con perfil, manteniendo fijo el seguimiento. El error absoluto medio y los votos se refieren a la red antes de aplicar la política. En la rama sin techo son posibles valores superiores a 255.",
        ]
    )
    table = []
    for k in (109, 110, 111):
        rec = read(f"r112/Recorte{k}.json")
        for z in rec["pairs"]:
            table.append(
                [
                    f"{k} · "
                    + ("R" if z["channels"] == 1 else "RGB")
                    + " × "
                    + f(z["gain"], 2),
                    f(rec["base"]["dateMAE"]),
                    f(z["free"]["dateMAE"]),
                    f(z["clip"]["dateMAE"]),
                    z["free"]["controlVotes"],
                    z["clip"]["controlVotes"],
                ]
            )
    text.append(
        grid(
            [
                "Modelo y ganancia",
                "Error original",
                "Sin techo",
                "Con techo",
                "Votos sin techo en controles",
                "Votos con techo en controles",
            ],
            table,
        )
    )
    (ROOT / "Tablas.md").write_text("\n\n".join(text) + "\n")


if __name__ == "__main__":
    main()
