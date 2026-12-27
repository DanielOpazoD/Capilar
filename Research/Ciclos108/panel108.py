"""Laboratorio local. Se ejecuta después de cerrar el examen final."""

import json
import math
import shutil

from campo108 import CACHE, ROOT, read

TITLES = (
    "Sin rebote",
    "Detención rápida",
    "Sin rebote",
    "Detención lenta",
    "Sin cambio",
    "Sin cruce en 10 s",
    "Con rebote",
    "Con rebote",
    "Destello",
    "Cambio de luz",
)


def classify(row, method):
    e = row[method]
    if not e:
        return "silence"
    if row["T"] is None:
        return "false"
    if e["at"] + 1e-7 < row["start"] + row["T"]:
        return "early"
    return "hit" if abs(e["t90"] - row["T"]) < 0.5 else "miss"


def choose(rows, charts):
    """Ilustraciones a posteriori. Elegir los pares sin alterar las métricas."""
    hands = {}
    for r in rows:
        hands.setdefault(r["seed"], {})[r["slot"]] = r

    def response(hand, slots):
        samples = [hand[n] for n in slots]
        hits = sum(classify(r, "event") == "hit" for r in samples)
        previous = sum(classify(r, "base") == "hit" for r in samples)
        movement = sum(
            abs((r["event"] or {}).get("t90", 0) - (r["base"] or {}).get("t90", 0))
            for r in samples
        )
        return (
            all(r["key"] in charts for r in samples),
            hits - previous,
            hits,
            movement,
        )

    def distance(hand, a, b):
        left, right = (charts.get(hand[slot]["key"]) for slot in (a, b))
        if not left or not right:
            return -1
        return max(abs(x - y) for x, y in zip(left["p"], right["p"]))

    slow = [h for h in hands.values() if h[2]["T"] >= 6] or list(hands.values())
    quick = max(hands.values(), key=lambda h: response(h, (0, 6)))
    long = max(slow, key=lambda h: response(h, (2, 7)))
    # Contrastar un cruce tardío con la detención de esa misma mano.
    stopped = max(
        slow,
        key=lambda h: (
            distance(h, 2, 3) >= 0,
            bool(h[2]["event"]) or bool(h[3]["event"]),
            distance(h, 2, 3),
        ),
    )

    def risk(r):
        h = hands[r["seed"]]
        return (
            bool(r["event"]) and not r["base"],
            bool(r["event"]),
            bool(r["base"]),
            r["slot"] == 9,
            distance(h, 9, 3),
        )

    worst = max((r for r in rows if r["T"] is None), key=risk)
    first = worst["slot"]
    return [
        (quick, (0, 6)),
        (long, (2, 7)),
        (stopped, (2, 3)),
        (hands[worst["seed"]], (first, 9 if first == 3 else 3)),
    ]


def scenes(k, curves):
    rows = read(ROOT / f"r{k}/Lecturas.json")
    charts = curves["curves"]
    times = curves["times"]
    if len(times) != 38 or any(
        abs(t - 0.5 - j / 4) > 1e-6 for j, t in enumerate(times)
    ):
        raise ValueError("Se esperaban 38 centros de ventana entre 0,50 y 9,75 s")
    result = []
    groups = choose(rows, charts)
    for i, (hand, slots) in enumerate(groups):
        pair = []
        for slot in slots:
            row = hand[slot]
            src = CACHE / str(k) / row["arm"] / "clips" / (row["key"] + ".mp4")
            file = f"r{k}/muestra{i}-{slot}.mp4"
            shutil.copyfile(src, ROOT / file)
            c = charts.get(row["key"])
            if c is not None:
                for name in ("p", "d", "lo", "hi"):
                    if len(c[name]) != len(times) or not all(
                        math.isfinite(v) for v in c[name]
                    ):
                        raise ValueError(f"Curva inválida en {row['key']}")
                # Expresar el fin de cada ventana respecto de la retirada simulada.
                end = [round(t + 0.125 + row["onset"] - row["start"], 7) for t in times]
                c = dict(end=end, **{n: c[n] for n in ("p", "d", "lo", "hi")})
            pair.append(
                dict(
                    file=file,
                    key=row["key"],
                    ref=row["T"],
                    zero=row["start"],
                    readings=[
                        dict(value=(row[j] or {}).get("t90"), state=classify(row, j))
                        for j in ("base", "event")
                    ],
                    title=TITLES[slot],
                    glove=row["glove"],
                    seed=row["seed"],
                    trace=c,
                )
            )
        result.append(pair)
    return result


def metrics(data):
    result = {}
    for band in ("all", "slow", "long", "fast"):
        pairs = data["paired"]["total" if band == "all" else band]
        result[band] = {
            j: {
                **{
                    f: data[band][j][f]
                    for f in (
                        "valid",
                        "crossings",
                        "hit",
                        "mae",
                        "precision",
                        "coverage",
                    )
                },
                "both": pairs[j]["bothHit"],
                "pairs": pairs[j]["n"],
            }
            for j in ("base", "event", "anchor", "origin")
        }
    return result


def generate():
    data = []
    for k in (109, 110, 111, 113):
        folder = ROOT / f"r{k}"
        stats = read(folder / "Pares.json")
        meta = read(folder / "Balance.json")
        curves = read(folder / "Curvas.json")
        total = stats["global"]["all"]
        data.append(
            dict(
                k=k,
                model=curves["model"],
                title=meta["title"],
                note=meta["note"],
                ok=stats["pass"],
                metrics=metrics(stats["global"]),
                new=len(stats["newFPs"]),
                controls=total["event"]["controls"],
                before=total["base"]["fp"],
                after=total["event"]["fp"],
                baseline=read(folder / "Politica.json")["previous"] if k < 113 else 85,
                current=k if k < 113 else read(folder / "Cierre.json")["champion"],
                scenes=scenes(k, curves),
            )
        )
    data[-1]["scenes"].append(read(ROOT / "r113/Ejemplo.json")["clips"])
    data[-1]["stress"] = read(ROOT / "r113/Reto.json")
    data[-1]["drift"] = read(ROOT / "r113/Deriva.json")
    for key in ("stress", "drift"):
        if data[-1][key]["winner"] != data[-1]["current"]:
            raise ValueError("El lector del examen cambió después del cierre")
    data[-1]["light"] = [
        read(ROOT / f"r112/Recorte{j}.json") for j in (0, 109, 110, 111)
    ]
    data[-1]["shadows"] = read(ROOT / "r113/Sombras.json")["113"]["stats"]
    payload = json.dumps(
        data, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
    html = (
        (ROOT / "plantilla.html")
        .read_text()
        .replace("__DATA__", payload.replace("<", "\\u003c"))
    )
    (ROOT / "Panel.html").write_text(html)


if __name__ == "__main__":
    generate()
