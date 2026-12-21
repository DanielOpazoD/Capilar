"""Producir tablas derivadas del examen con Python estándar."""

from verificar173 import read, OUT, suffix, stats, methods


def fmt(v, n=3):
    return "—" if v is None else f"{v:.{n}f}".replace(".", ",")


def share(n, d):
    return f"{n}/{d} · {fmt(100 * n / d, 1)} %" if d else "—"


def main():
    contrast = read("Contraste.json")
    names = {
        "173": "General",
        "estres": "Luz y movimiento",
        "deriva": "Deriva de color",
    }
    labels = [
        "82B",
        "85",
        "130",
        "136",
        "142",
        "148",
        "148-R",
        "154",
        "160",
        "166",
        "172",
    ]
    lines = [
        "# Resultados del examen 173",
        "",
        "La precisión expresa la proporción de cifras válidas con error absoluto menor de 0,50 s. La cobertura incluye los fallos de registro en el denominador. Los falsos incluyen controles y anuncios prematuros. El error medio es absoluto. Los estratos de tiempo verdadero excluyen controles, por lo que en ellos se informa aparte de las anticipaciones.",
        "",
    ]

    def table(rows):
        lines.extend(
            [
                "| Lector | Cobertura | Precisión | Aciertos / recuperaciones | Error medio | Errores ≥1 s | Falsos |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for key, label in zip(methods, labels, strict=True):
            m = stats(rows, key)
            a, b, c = m["positive"], m["valid"], m["hit"]
            lines.append(
                f"| {label} | {share(b, a)} | {share(c, b)} | {share(c, a)} | {fmt(m['mae'])} s | {m['large']} | {m['fp']} |"
            )
        lines.append("")

    combined = []
    for bank, tag in suffix.items():
        rr = read("Lecturas" + tag + ".json")
        combined.extend(rr)
        lines.extend([f"## {names[bank]} · {len(rr)} videos", ""])
        table(rr)
        for name, lo, hi in [
            ("Menos de 3 s", 0.001, 3),
            ("De 3 a menos de 4 s", 3, 4),
            ("De 4 a menos de 6 s", 4, 6),
            ("De 6 a menos de 8 s", 6, 8),
            ("De 8 a 10 s", 8, 10.01),
        ]:
            sub = [r for r in rr if lo <= (r["T"] or 0) < hi]
            if sub and len(sub) != sum(bool(r["T"]) for r in rr):
                lines.extend([f"### {name}", ""])
                table(sub)
        lines.extend(
            [
                "### Cambio del 172 en las recuperaciones de 6 a menos de 8 s",
                "",
                "Intervalos descriptivos del 95 % de la diferencia. Se remuestrean manos completas 10.000 veces. Los cambios de cobertura, rendimiento global y precisión están en puntos porcentuales. El rendimiento global es la proporción de aciertos sobre todas las recuperaciones del tramo.",
                "",
                "| Comparador | Cobertura | Rendimiento global | Precisión | Error medio en s | Réplicas con ambas precisiones |",
                "|---|---:|---:|---:|---:|---:|",
            ]
        )
        for m, l in [
            ("base", "85"),
            ("last", "136"),
            ("reference", "142"),
            ("prior148", "148"),
            ("prior154", "154"),
            ("prior160", "160"),
            ("prior166", "166"),
        ]:
            ci = contrast[bank]["middle"]["interval"].get(m, {})

            def bounds(q):
                v = ci.get(q)
                a, n = (1, 3) if q == "mae" else (100, 1)
                return "—" if not v else f"{fmt(a * v[0], n)} a {fmt(a * v[1], n)}"

            n = (ci.get("precision") or [0, 0, 0])[2]
            lines.append(
                "| "
                + l
                + " | "
                + " | ".join(
                    bounds(q) for q in ["coverage", "yield", "precision", "mae"]
                )
                + f" | {n} |"
            )
        lines.extend(
            [
                "",
                "### Cobertura por condición",
                "",
                "| Grupo | 85 | 136 | 148 | 160 | 166 | 172 | Aciertos del 172 | Falsos del 172 |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        groups = {
            q: [r for r in rr if r["glove"] == v]
            for q, v in [("Sin guante", False), ("Con guante", True)]
        }
        groups.update(
            {
                f"Cámara {q}": [r for r in rr if r["camera"] == q]
                for q in sorted(set(r["camera"] for r in rr))
            }
        )
        if bank == "estres":
            groups.update(
                {
                    q: [r for r in rr if r["slot"] // 2 == i]
                    for i, q in enumerate(
                        ["Sin intervención añadida", "Foco", "Movimiento", "Ambos"]
                    )
                }
            )
        for title, sub in groups.items():
            mm = [
                stats(sub, m)
                for m in ("base", "last", "prior148", "prior160", "prior166", "event")
            ]
            lines.append(
                "| "
                + title
                + " | "
                + " | ".join(share(m["valid"], m["positive"]) for m in mm)
                + f" | {mm[-1]['hit']} | {mm[-1]['fp']} |"
            )
        lines.append("")
    lines.extend(
        [
            "## Suma descriptiva de los tres bancos",
            "",
            "La prevalencia y las condiciones de esta mezcla artificial no representan una población clínica.",
            "",
        ]
    )
    table(combined)
    (OUT.parent / "Tablas.md").write_text("\n".join(lines).strip() + "\n")


if __name__ == "__main__":
    main()
