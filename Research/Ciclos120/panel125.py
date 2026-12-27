"""Ejemplos descriptivos elegidos una vez abierto el examen."""

import json, shutil
import numpy as np
from verificar125 import ROOT, OUT, score, suffix, read, methods
from bancos120 import folder, load_np, oracle, CACHE, NEW, names


def classify(r, k):
    s = score(r, r[k])
    state = (
        "silence"
        if not s["emitted"]
        else "early"
        if s["early"]
        else "false"
        if s["fp"]
        else "hit"
        if s["hit"]
        else "miss"
    )
    return dict(value=s["t"], state=state)


def examples(k, bank, rr):
    u = load_np(folder(k) / "122.npz")
    d, c = oracle(k, rr)
    hands = {}
    for r in rr:
        hands.setdefault(r["seed"], {})[r["slot"]] = r
    if bank == "125":
        titles = [
            "Breve",
            "Detención",
            "Largo",
            "Detención",
            "Sin cambio",
            "En curso",
            "Rebote",
            "Rebote",
            "Destello",
            "Deriva",
        ]
        requests = [
            ("Lento y detención", 2, 3),
            ("Respuesta con rebote", 2, 7),
            ("Dos respuestas rápidas", 0, 6),
            ("Breve y detención", 0, 1),
            ("Pulpejo sin cambio", 4, 5),
            ("Destello", 3, 8),
            ("Cambio de color", 3, 9),
            ("Acierto a 8,61 s", 2, 7),
            ("Sobreestimación a 7,36 s", 2, 7),
        ]
    elif bank == "deriva":
        titles = ["Original", "Original", "Deriva", "Deriva"]
        requests = [
            ("Mismo relleno", 0, 2),
            ("Dos detenciones", 1, 3),
            ("Respuesta más larga", 0, 2),
        ]
    else:
        titles = (
            ["Original"] * 2 + ["Luz móvil"] * 2 + ["Movimiento"] * 2 + ["Ambos"] * 2
        )
        requests = [
            ("Foco móvil", 0, 2),
            ("Movimiento", 0, 4),
            ("Ambos cambios", 0, 6),
            ("Dos controles", 1, 7),
        ]
    values = []
    for j, (name, a, b) in enumerate(requests):

        def rank(h):
            if bank == "125" and j in (7, 8):
                return h[a]["seed"] == (5500031 if j == 7 else 5500042)
            pair = [h[a], h[b]]
            z = [score(r, r["event"]) for r in pair]
            prev = [score(r, r["base"]) for r in pair]
            target = h[a]["T"] or 0
            return (
                all(r["idx"] is not None for r in pair),
                target >= 6 if bank == "125" and j in [0, 1] else True,
                target if bank == "deriva" and j == 2 else 0,
                sum(x["fp"] for x in z),
                sum(x["emitted"] != y["emitted"] for x, y in zip(z, prev)),
                sum(x["hit"] != y["hit"] for x, y in zip(z, prev)),
                sum(x["emitted"] for x in z),
                target,
            )

        h = max(hands.values(), key=rank)
        pair = []
        for side, slot in enumerate([a, b]):
            r = h[slot]
            i = r["idx"]
            assert i is not None
            f = f"r125/{bank}-{j}-{side}.mp4"
            shutil.copyfile(
                CACHE / bank / r["arm"] / "clips" / (r["key"] + ".mp4"), ROOT / f
            )

            def rounded(x):
                return np.array(x, dtype=float).round(5).tolist()

            trace = dict(
                end=rounded(0.625 + 0.25 * np.arange(38) + r["onset"] - r["start"]),
                vote=rounded(u["curve"][i]),
                recovery=rounded(1 - u["deficit"][i]),
                trueRecovery=rounded(1 - d[i]),
                rgb=rounded(16 * u["rgb"][i].reshape(38, 13, 3)),
                ideal=rounded(16 * c[i].reshape(38, 13, 3)),
                scale=rounded(16 * u["scale"][i].reshape(38, 13, 3)),
            )
            pair.append(
                dict(
                    file=f,
                    trace=trace,
                    zero=r["start"],
                    seed=r["seed"],
                    title=titles[slot],
                    ref=r["T"],
                    reason=r["reason"],
                    glove=r["glove"],
                    readings=[classify(r, m) for m in methods],
                )
            )
        values.append(dict(name=name, clips=pair))
    return values


def main():
    tests = []
    for k in NEW:
        bank = names[k]
        tag = suffix[bank]
        rr = read(f"Lecturas{tag}.json")
        d = read(f"Medidas{tag}.json")
        label = {
            "125": "Confirmación",
            "deriva": "Deriva de color",
            "estres": "Luz y movimiento",
        }[bank]
        tests.append(
            dict(
                tag=tag,
                label=label,
                metrics={m: d[m] for m in ["all", "slow"]},
                new=d["new"],
                missing=d["missing"],
                n=len(rr),
                scenes=examples(k, bank, rr),
            )
        )
    report = dict(tests=tests, approved=read("Dictamen.json")["passAll"])
    (ROOT / "Panel.html").write_text(
        (ROOT / "plantilla.html")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(
                report, allow_nan=False, ensure_ascii=False, separators=(",", ":")
            ).replace("<", "\\u003c"),
        )
    )


if __name__ == "__main__":
    main()
