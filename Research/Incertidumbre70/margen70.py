"""Contraste ideal entre hermanos y respuesta a una detención. No se usa en inferencia."""

from collections import defaultdict
from statistics import NormalDist

import numpy as np
from capas66 import save

from banco70 import HERE
from bandas70 import components, supervised
from evaluar70 import batch, metrics
from politica70 import checked


def paired(name):
    data = list(supervised(name))
    out = []
    for j in range(0, len(data), 6):
        for k in (j, j + 2):
            x, b, p, a = data[k]
            y, c, q, e = data[k + 1]
            assert x["seed"] == y["seed"] and y["case"] == "gemelo" and x["T"] is not None
            # Las dos lecturas se computaron sobre películas individuales antes de unirlas.
            ok = p["signal"] is not None and q["signal"] is not None
            near = x["T"]
            row = dict(time=near, available=ok, delta=e["g"] - a["g"])
            if ok:
                u, v = (components(t["signal"]) for t in (p, q))
                row.update(
                    correctG=u["g"][0] < v["g"][0],
                    correctD=u["d"][0] < v["d"][0],
                    correctZ=np.mean(p["signal"]["z"]) > np.mean(q["signal"]["z"]),
                    prediction=v["g"][0] - u["g"][0],
                )
            out.append(row)
    return out


def sensitivity(rows):
    pairs = [r for r in rows if r["available"]]
    signal = [r["delta"] for r in pairs]
    normal = NormalDist()

    # Ejercicio hipotético unidimensional. Conociendo el valor individual si se hubiese detenido,
    # una cola izquierda al 1 % y un error gaussiano independiente en el residual promedio.
    def detection(sd):
        return float(np.mean([normal.cdf(x / sd - normal.inv_cdf(0.99)) for x in signal]))

    return dict(
        pairs=len(rows),
        seen=len(pairs),
        meanGap=float(np.mean(signal)),
        medianGap=float(np.median(signal)),
        order={
            k: float(np.mean([r[k] for r in pairs]))
            for k in ("correctG", "correctD", "correctZ", "prediction")
        },
        ideal={str(v): detection(v) for v in (0.1, 0.25, 0.5, 1.0, 2.0)},
    )


def report():
    rule = checked()
    rows = paired("examen") + paired("replica")
    paired_curves = {
        f"{low}-{high}": sensitivity([r for r in rows if low <= r["time"] < high])
        for low, high in [(6, 7.5), (7.5, 9), (9, 9.5)]
    }
    ladder = defaultdict(list)
    for v in batch("escalera", rule):
        ladder[v["r"]["case"]].append(v)
    rates = {}
    for end, subset in ladder.items():
        seen = [v for v in subset if v["comp"]]
        rates[end] = dict(
            visible=len(seen),
            meanDeficit=float(np.mean([v["comp"]["d"][0] for v in seen])),
            meanTarget=float(np.mean([v["truth"]["d"] for v in seen])),
            below=sum(v["bands"]["d"]["upper"] < 0.10 for v in seen),
            metrics=metrics(subset),
        )
    save(HERE / "Margen.json", dict(pairs=paired_curves, levels=rates))


if __name__ == "__main__":
    report()
