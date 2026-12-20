"""Comparaciones por tipo de cámara, tiempo y condición."""

from verificar143 import read, score, OUT, methods, suffix, stats
import random, json


def breakdown(rows):
    base = [score(r, r["base"]) for r in rows]
    final = [score(r, r["event"]) for r in rows]
    changes = {}
    for i, (a, b) in enumerate(zip(base, final)):
        r = rows[i]
        c = (
            "kept"
            if a["emitted"] and b["emitted"]
            else "removed"
            if a["emitted"]
            else "added"
            if b["emitted"]
            else "silent"
        )
        item = changes.setdefault(
            c, dict(n=0, hitsBefore=0, hitsAfter=0, falseBefore=0, falseAfter=0)
        )
        for name, v in [
            ("n", 1),
            ("hitsBefore", a["hit"]),
            ("hitsAfter", b["hit"]),
            ("falseBefore", a["fp"]),
            ("falseAfter", b["fp"]),
        ]:
            item[name] += int(v)
    return changes


def fmt(x):
    return "—" if x is None else f"{x:.3f}".replace(".", ",")


def ratio(a, b):
    return f"{a}/{b} ({100 * a / b:.2f} %)".replace(".", ",") if b else "—"


def table(data):
    lines = [
        "| Lector | Cifras/cruces | Aciertos/cifras | Aciertos/cruces | Error medio en s | ≥1 s | Falsos |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for k, name in zip(
        methods,
        [
            "82B",
            "85",
            "130",
            "136",
            "142",
        ],
    ):
        m = data[k]
        lines.append(
            "| "
            + " | ".join(
                [
                    name,
                    ratio(m["valid"], m["positive"]),
                    ratio(m["hit"], m["valid"]),
                    ratio(m["hit"], m["positive"]),
                    fmt(m["mae"]),
                    str(m["large"]),
                    str(m["fp"]),
                ]
            )
            + " |"
        )
    return "\n".join(lines)


def main():
    doc = [
        "# Comparación por etapas y duración",
        "Cada bloque usa las mismas tomas para todos los lectores. La cobertura cuenta todas las recuperaciones. La precisión se mide sobre fechas válidas y el acierto exige menos de medio segundo de error absoluto. Los falsos incluyen emisiones prematuras. La columna ≥1 s cuenta errores absolutos grandes entre las cifras válidas.",
    ]
    post = {}
    for k, tag in suffix.items():
        d = read("Medidas" + tag + ".json")
        rr = read("Lecturas" + tag + ".json")
        post[k] = dict(changes=breakdown(rr))
        strata = {}
        for axis in ("glove", "camera"):
            for value in sorted(set(r[axis] for r in rr), key=str):
                key = (
                    ("Con guante" if value else "Sin guante")
                    if axis == "glove"
                    else "Cámara " + str(value)
                )
                subset = [r for r in rr if r[axis] == value]
                strata[key] = {m: stats(subset, m) for m in ("base", "event")}
        post[k]["strata"] = strata
        name = {
            "143": "Confirmación",
            "estres": "Luz y movimiento",
            "deriva": "Deriva cromática",
        }[k]
        doc.extend(
            [
                f"## {name} · {len(rr)} videos",
                table(d["all"]),
                "### De 6 a menos de 8 s",
                table(d["middle"]),
                "### Desde 6 s",
                table(d["slow"]),
            ]
        )
        if k == "143":
            doc += [
                "### Por duración del T90 simulado",
                "| Tiempo | Cifras 85 | Cifras 142 | Aciertos 85 | Aciertos 142 | Error 85 | Error 142 |\n|---|---:|---:|---:|---:|---:|---:|\n"
                + "\n".join(
                    "| "
                    + " | ".join(
                        [label]
                        + [
                            ratio(v[m][j], v[m]["crossings"])
                            for j in ("valid", "hit")
                            for m in ("base", "event")
                        ]
                        + [fmt(v[m]["mae"]) for m in ("base", "event")]
                    )
                    + " |"
                    for label, v in zip(
                        ["<3 s", "3 a <4 s", "4 a <6 s", "6 a <8 s", "8 a 10 s"],
                        d["audit"]["global"]["bands"].values(),
                    )
                ),
            ]
            for g in ("all", "slow"):
                ci = d["audit"]["global"][g]["ci"]
                doc.append(
                    ("Total" if g == "all" else "Desde 6 s")
                    + ". Intervalo descriptivo del 95 % del cambio de error medio frente a 85, por remuestreo de manos, de "
                    + fmt(ci["mae"][0])
                    + " a "
                    + fmt(ci["mae"][1])
                    + " s."
                )
        else:
            for condition, t in d["conditions"].items():
                doc.extend(["### " + condition.capitalize(), table(t)])
        doc.append("### Guante y cámara simulados")
        doc.append(
            "| Grupo | Recuperaciones | Cifras 85 → 142 | Aciertos 85 → 142 | Falsos 85 → 142 | Error 85 → 142 en s |\n|---|---:|---:|---:|---:|---:|\n"
            + "\n".join(
                "| "
                + " | ".join(
                    [label, str(x["base"]["positive"])]
                    + [
                        " → ".join(
                            fmt(x[m][f]) if f == "mae" else str(x[m][f])
                            for m in ("base", "event")
                        )
                        for f in ("valid", "hit", "fp", "mae")
                    ]
                )
                + " |"
                for label, x in strata.items()
            )
        )
    (OUT / "Secundario.json").write_text(
        json.dumps(post, indent=1, allow_nan=False) + "\n"
    )
    (OUT.parent / "Tablas.md").write_text("\n\n".join(doc) + "\n")


if __name__ == "__main__":
    main()
