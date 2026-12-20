"""Laboratorio local. Ejemplos ilustrativos elegidos después del cierre."""

from verificar import OUT, ROOT, suffix, read, methods, score
import json, shutil

cache = ROOT.parents[1] / "build/ciclos114"


def classify(r, k):
    x = score(r, r[k])
    return dict(
        value=x["t"],
        state="silence"
        if not x["emitted"]
        else "early"
        if x["early"]
        else "false"
        if x["fp"]
        else "hit"
        if x["hit"]
        else "miss",
    )


def examples(bank, rows, curves):
    hands = {}
    for r in rows:
        hands.setdefault(r["seed"], {})[r["slot"]] = r
    if bank == "119":
        requests = [
            ("Recuperación y detención", 2, 3),
            ("Rebote lento", 2, 7),
            ("Rebote rápido", 0, 6),
            ("Luz en dos controles", 3, 9),
            ("Destello sin cruce", 3, 8),
            ("Detención al 89,37 %", 0, 1),
            ("Detención al 89,30 %", 0, 1),
        ]
        titles = [
            "Breve",
            "Detención",
            "Largo",
            "Detención",
            "Sin cambio",
            "En curso",
            "Con rebote",
            "Con rebote",
            "Destello",
            "Cambio de luz",
        ]
    elif bank == "deriva":
        requests = [
            ("Misma recuperación", 0, 2),
            ("Dos detenciones", 1, 3),
            ("Pérdida de seguimiento", 1, 3),
        ]
        titles = ["Original", "Original", "Deriva", "Deriva"]
    else:
        requests = [
            ("Foco móvil", 0, 2),
            ("Movimiento", 0, 4),
            ("Ambos cambios", 0, 6),
            ("Dos controles", 1, 7),
        ]
        titles = (
            ["Original"] * 2 + ["Luz móvil"] * 2 + ["Movimiento"] * 2 + ["Ambos"] * 2
        )
    pairs = json.loads((ROOT / "r118/Trayectoria.json").read_text())["pairs"]
    visibility = {
        row["key"]: dict(end=z["grid"][12:], vis=row["visibility"][12:])
        for z in pairs
        for row in z["series"]
    }
    values = []
    for j, (title, s, t) in enumerate(requests):

        def rank(h):
            pair = [h[s], h[t]]
            if title.startswith("Detención al"):
                return h[s]["seed"] == (5200009 if j == 5 else 5200013)
            if "seguimiento" in title:
                return (
                    sum(r["idx"] is None for r in pair) == 1,
                    h[s]["seed"] == 5300040,
                )
            tests = [score(r, r["event"]) for r in pair]
            prior = [score(r, r["base"]) for r in pair]
            return (
                all(r["idx"] is not None for r in pair),
                sum(x["fp"] for x in tests),
                sum(x["hit"] != b["hit"] for x, b in zip(tests, prior)),
                sum(x["hit"] for x in tests),
                sum(x["emitted"] for x in tests),
                h[s]["T"] or 0,
            )

        h = max(hands.values(), key=rank)
        clips = []
        for side, slot in enumerate((s, t)):
            r = h[slot]
            f = f"r119/{bank}-{j}-{side}.mp4"
            src = cache / bank / r["arm"] / "clips" / (r["key"] + ".mp4")
            shutil.copyfile(src, ROOT / f)
            c = curves.get(r["key"])
            if c:
                c["end"] = [
                    round(0.625 + 0.25 * i + r["onset"] - r["start"], 6)
                    for i in range(38)
                ]
            clips.append(
                dict(
                    seed=r["seed"],
                    glove=r["glove"],
                    ref=r["T"],
                    zero=r["start"],
                    trace=c,
                    visibility=visibility.get(r["key"]),
                    file=f,
                    title=titles[slot],
                    readings=[
                        classify(r, k) for k in ("origin", "base", "graph", "event")
                    ],
                    reason=r["reason"],
                )
            )
        values.append(dict(name=title, clips=clips))
    return values


def main():
    data = []
    for bank, tag in suffix.items():
        rr = read("Lecturas" + tag + ".json")
        d = read("Medidas" + tag + ".json")
        curves = read("Curvas" + tag + ".json")
        data.append(
            dict(
                k=bank,
                label={
                    "119": "Confirmación",
                    "deriva": "Deriva de color",
                    "estres": "Luz y movimiento",
                }[bank],
                tag=tag,
                metrics={g: d[g] for g in ("all", "slow")},
                n=len(rr),
                missing=d["missing"],
                new=d["new"],
                scenes=examples(bank, rr, curves),
            )
        )
    result = dict(
        tests=data,
        approved=read("Dictamen.json")["passAll"],
        risk=read("Secundario.json")["119"]["risk"],
    )
    html = (
        (ROOT / "plantilla.html")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(
                result, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).replace("<", "\\u003c"),
        )
    )
    (ROOT / "Panel.html").write_text(html)


if __name__ == "__main__":
    main()
