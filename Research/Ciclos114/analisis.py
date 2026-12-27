"""Análisis secundario de riesgo a igual cobertura y corrección sobre los mismos casos."""

from verificar import read, score, OUT, methods, suffix, stats
import random, json


def risk(rows):
    pos = [r for r in rows if r["T"] is not None and r["diagnostic"]]

    def miss(r, key):
        return abs(r["diagnostic"][key] - r["T"]) >= 0.5

    def both(r):
        return miss(r, "peak") and miss(r, "direct")

    def diff(r):
        return abs(r["diagnostic"]["direct"] - r["diagnostic"]["peak"])

    def report(rr):
        return dict(
            n=len(rr),
            shared=sum(both(r) for r in rr),
            directMiss=sum(miss(r, "direct") for r in rr),
            rawMiss=sum(miss(r, "raw") for r in rr),
            adjustedMiss=sum(miss(r, "adjusted") for r in rr),
            maeRaw=sum(abs(r["diagnostic"]["raw"] - r["T"]) for r in rr)
            / max(1, len(rr)),
            maeAdjusted=sum(abs(r["diagnostic"]["adjusted"] - r["T"]) for r in rr)
            / max(1, len(rr)),
        )

    groups = {}
    for r in pos:
        groups.setdefault(
            (sum(r["T"] >= cut for cut in [4, 6, 8]), r["diagnostic"]["quality"] >= 0),
            [],
        ).append(r)

    def half(key):
        return [
            r for rr in groups.values() for r in sorted(rr, key=key)[: len(rr) // 2]
        ]

    rng = random.Random(117)
    byrisk = half(lambda r: r["diagnostic"]["shared"])
    perm = []
    # Permutar bloques de riesgo entre manos, conservando el orden de las variantes
    # dentro de mano. Las incompletas se agrupan por las ranuras presentes.
    byhand = {}
    for r in pos:
        byhand.setdefault(r["seed"], {})[r["slot"]] = r
    partitions = {}
    for hand, v in byhand.items():
        partitions.setdefault(tuple(sorted(v)), []).append(hand)
    for _ in range(1000):
        shuffle = {}
        for hands in partitions.values():
            shuffle.update(zip(hands, rng.sample(hands, len(hands))))
        selected = half(
            lambda r: byhand[shuffle[r["seed"]]][r["slot"]]["diagnostic"]["shared"]
        )
        perm.append(sum(both(r) for r in selected))
    perm.sort()
    return dict(
        all=report(pos),
        slow=report([r for r in pos if r["T"] >= 6]),
        agreed=report([r for r in pos if diff(r) < 0.25]),
        learned=report(byrisk),
        agreement=report(half(diff)),
        quality=report(half(lambda r: -r["diagnostic"]["quality"])),
        permuted=[perm[j] for j in [24, 499, 974]],
        brier=sum((r["diagnostic"]["shared"] - float(both(r))) ** 2 for r in pos)
        / len(pos),
    )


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
        "| Lector | Cifras/cruces | Aciertos/cifras | Aciertos/cruces | Error medio en s | Falsos |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for k, name in zip(
        methods,
        [
            "82B",
            "85",
            "110",
            "114 · veto",
            "115 · recorte rígido",
            "116 · corroboración",
            "117 · final",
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
                    str(m["fp"]),
                ]
            )
            + " |"
        )
    return "\n".join(lines)


def main():
    doc = [
        "# Comparación por etapas y duración",
        "Cada bloque usa las mismas tomas para todos los lectores. La cobertura cuenta todas las recuperaciones. La precisión se mide sobre fechas válidas y el acierto exige menos de medio segundo de error absoluto. Los falsos incluyen emisiones prematuras. El ciclo 118 es una guía de captura, sin modificar el cálculo del 117.",
    ]
    post = {}
    for k, tag in suffix.items():
        d = read("Medidas" + tag + ".json")
        rr = read("Lecturas" + tag + ".json")
        post[k] = dict(changes=breakdown(rr), risk=risk(rr))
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
            "119": "Confirmación",
            "estres": "Luz y movimiento",
            "deriva": "Deriva cromática",
        }[k]
        doc.extend(
            [
                f"## {name} · {len(rr)} videos",
                table(d["all"]),
                "### Desde 6 s",
                table(d["slow"]),
            ]
        )
        if k == "119":
            doc += [
                "### Por duración del T90 simulado",
                "| Tiempo | Cifras 85 | Cifras 117 | Aciertos 85 | Aciertos 117 | Error 85 | Error 117 |\n|---|---:|---:|---:|---:|---:|---:|\n"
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
            "| Grupo | Recuperaciones | Cifras 85 → 117 | Aciertos 85 → 117 | Falsos 85 → 117 | Error 85 → 117 en s |\n|---|---:|---:|---:|---:|---:|\n"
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
