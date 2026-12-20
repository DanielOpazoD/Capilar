"""Panel autocontenido salvo los MP4 que residen a su lado."""

import json
import shutil
import numpy as np
from rasgos83 import curves
from banco83 import HOME, HERE
from auditoria.pares82 import score


def read(k):
    return json.loads((HERE / (k + ".json")).read_text())


def examples():
    records = read("Lecturas")
    tracks = {}
    for name in ["Lecturas", "Reto"]:
        with np.load(HOME / (name + ".npz")) as f:
            deficit = curves(f["out"])[4].mean(1)
        for rec in read(name):
            if rec["idx"] is not None:
                tracks[rec["key"]] = (100 * (1 - deficit[rec["idx"]])).round(2).tolist()
    hands = {}
    for r in records:
        hands.setdefault(r["seed"], {})[r["slot"]] = r
    examples = []

    def add(label, description, clips):
        first = clips[0]
        items = []
        for r in clips:
            path = HOME / r["arm"] / "clips" / (r["key"] + ".mp4")
            target = "Caso%d-%d.mp4" % (len(examples) + 1, len(items) + 1)
            shutil.copyfile(path, HERE / target)
            items.append(
                dict(
                    file=target,
                    mode=r["mode"],
                    slot=r["slot"],
                    truth=r["T"],
                    start=r["start"],
                    old=score(r, r["base"]),
                    new=score(r, r["event"]),
                    reason=r["reason"],
                    offset=r["onset"] - r["start"],
                    online=score(r, r["online"]),
                    track=tracks.get(r["key"]),
                )
            )
        examples.append(
            dict(
                title=label,
                note=description,
                seed=first["seed"],
                glove=first["glove"],
                items=items,
            )
        )

    def pair(h):
        return [h[2], h[7]]

    def hits(h, k):
        return sum(score(r, r[k])["hit"] for r in pair(h))

    def emits(h):
        return sum(bool(r["event"]) for r in pair(h))

    slow = [h for h in hands.values() if h[2]["T"] >= 6]
    first = max(slow, key=lambda h: (hits(h, "event"), -hits(h, "base"), h[2]["T"]))
    add(
        "01 · Recuperación lenta",
        "La curva latente alcanza el 90 % en el mismo instante. Solo cambia el rebote posterior.",
        pair(first),
    )
    other = max(
        [h for h in slow if h is not first],
        key=lambda h: (
            hits(h, "event") == 1,
            emits(h) == 1,
            emits(h),
            -hits(h, "event"),
        ),
    )
    add(
        "02 · Caso difícil",
        "Comprueba si cambia la decisión al quitar el rebote. Sin cifra significa que el lector se abstuvo.",
        pair(other),
    )
    stop = max(
        slow,
        key=lambda h: (
            sum(bool(h[j]["event"]) for j in (3, 8, 9)),
            sum(h[j]["confidence"] or -50 for j in (8, 9)),
        ),
    )
    add(
        "03 · Detención y reflejos",
        "El tejido se detiene antes del 90 % en las tres películas. Cambia la luz sobre el pulpejo. Cualquier cifra sería un falso positivo.",
        [stop[j] for j in (3, 8, 9)],
    )
    rr = read("Reto")
    sets = [rr[j : j + 6] for j in range(0, len(rr), 6)]
    cross = max(
        sets,
        key=lambda h: (
            len(set(bool(r["event"]) for r in h[::2])),
            sum(bool(r["event"]) for r in h[::2]),
            h[0]["T"],
        ),
    )
    add(
        "04 · Cruce y reflejos",
        "La recuperación es la misma en los tres videos. Este ensayo secundario comprueba si el reflejo oculta un cruce verdadero.",
        cross[::2],
    )
    quick = max(
        hands.values(),
        key=lambda h: (
            sum(score(h[j], h[j]["event"])["hit"] for j in (0, 6)),
            h[0]["T"],
        ),
    )
    add(
        "05 · Recuperación rápida",
        "La comparación rápida ayuda a identificar si la diferencia entre versiones se concentra en los tiempos cortos.",
        [quick[0], quick[6]],
    )
    return examples


def main():
    a = read("auditoria/Pares")
    d = a["global"]
    data = dict(
        examples=examples(),
        results={k: d[k] for k in ("all", "fast", "long", "slow")},
        paired=d["paired"],
        bands=a["bands"],
        challenge=read("Desafio"),
        false=len(a["newFPs"]),
        passed=all(read("Resultados")["decision"].values()),
    )
    (HERE / "Panel.html").write_text(
        (HERE / "plantilla.html")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(
                data, ensure_ascii=False, separators=(",", ":"), allow_nan=False
            ),
        )
    )


if __name__ == "__main__":
    main()
