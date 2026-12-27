"""Ejemplos descriptivos elegidos una vez abierto el examen."""

import json, shutil
import numpy as np
from verificar143 import ROOT, OUT, score, suffix, read, methods, stats
from bancos138 import folder, load_np, CACHE, NEW, names


def classify(r, k):
    s = score(r, r[k])
    state = (
        "silence"
        if not s["emitted"]
        else (
            "early"
            if s["early"]
            else "false" if s["fp"] else "hit" if s["hit"] else "miss"
        )
    )
    return dict(value=s["t"], state=state)


def examples(k, bank, rr):
    u = load_np(folder(k) / "140.npz")
    from campo138 import truth, profiles
    from pesos140 import load
    import torch

    torch.set_num_threads(1)
    x = profiles(bank)[1]

    def signals(i):
        with torch.inference_mode():
            a = torch.as_tensor(x[i : i + 1])
            z = np.stack([net(a)[4][0].numpy() for net in load()])
            return z.mean(0), z.std(0)

    def curves(i):
        current = u["level"][i].mean(0)[:, None]
        return np.stack(
            [
                np.concatenate([current, u[k][i].mean(0)], axis=1)
                for k in ("exp", "hybrid", "neural")
            ],
            axis=-1,
        )

    d, c = truth(bank, [r for r in rr if r["idx"] is not None])
    hands = {}
    for r in rr:
        hands.setdefault(r["seed"], {})[r["slot"]] = r
    if bank == "143":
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
            ("Mismo inicio, distinto final", 2, 7),
            ("Dos respuestas rápidas", 0, 6),
            ("El falso compartido", 0, 1),
            ("Pulpejo sin cambio", 4, 5),
            ("Destello", 3, 8),
            ("Cambio de color", 3, 9),
            ("Comparar los relojes", 2, 7),
            ("Una fecha difícil", 2, 7),
        ]
    elif bank == "deriva":
        titles = ["Original", "Original", "Deriva", "Deriva"]
        requests = [
            ("Mismo relleno", 0, 2),
            ("Control con y sin deriva", 1, 3),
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
            ("Misma mano, dos desenlaces", 0, 1),
        ]
    values = []
    for j, (name, a, b) in enumerate(requests):

        def rank(h):

            pair = [h[a], h[b]]
            z = [score(r, r["event"]) for r in pair]
            prev = [score(r, r["base"]) for r in pair]
            target = h[a]["T"] or 0
            return (
                all(r["idx"] is not None for r in pair),
                6 <= target < 8 if bank == "143" and j in [0, 1, 7, 8] else True,
                (
                    max(
                        [
                            (m["error"] - n["error"])
                            for m, n in zip(prev, z)
                            if m["valid"] and n["valid"]
                        ]
                        + [-10.0]
                    )
                    if j == 7
                    else max((n["error"] or 0) for n in z) if j == 8 else 0
                ),
                sum(q["hit"] for q in z) if j == 0 and bank == "143" else 0,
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
            f = f"r143/{bank}-{j}-{side}.mp4"
            shutil.copyfile(
                CACHE / bank / r["arm"] / "clips" / (r["key"] + ".mp4"), ROOT / f
            )

            def rounded(x):
                return np.array(x, dtype=float).round(5).tolist()

            rgb, scale = signals(i)
            trace = dict(
                end=rounded(0.625 + 0.25 * np.arange(38) + r["onset"] - r["start"]),
                quantile=rounded(1 - curves(i)),
                vote=rounded((1 / (1 + np.exp(-u["vote"][i]))).mean(0)),
                recovery=rounded(1 - u["level"][i].mean(0)),
                trueRecovery=rounded(1 - d[i]),
                rgb=rounded(16 * rgb.reshape(38, 13, 3)),
                ideal=rounded(16 * c[i].reshape(38, 13, 3)),
                scale=rounded(16 * scale.reshape(38, 13, 3)),
            )
            pair.append(
                dict(
                    file=f,
                    trace=trace,
                    zero=r["start"],
                    seed=r["seed"],
                    title=(
                        ["Recuperación", "Detención"][slot]
                        if bank == "estres" and j == 4
                        else titles[slot]
                    ),
                    ref=r["T"],
                    reason=r["reason"],
                    audit=r["diagnostic"],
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
            "143": "Confirmación",
            "deriva": "Deriva de color",
            "estres": "Luz y movimiento",
        }[bank]
        bins = []
        for lo in (6, 6.5, 7, 7.5):
            subset = [r for r in rr if lo <= (r["T"] or 0) < lo + 0.5]
            bins.append(dict(lo=lo, rows=[stats(subset, m) for m in ["base", "event"]]))
        tests.append(
            dict(
                tag=tag,
                bank=bank,
                bins=bins,
                label=label,
                metrics={m: d[m] for m in ["all", "middle", "slow"]},
                new=d["new"],
                missing=d["missing"],
                n=len(rr),
                scenes=examples(k, bank, rr),
            )
        )
    report = dict(
        tests=tests,
        approved=read("Dictamen.json")["passAll"],
        forecast=read("Pronostico.json"),
        swap=read("Intercambio.json"),
        order=read("Orden.json"),
    )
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
