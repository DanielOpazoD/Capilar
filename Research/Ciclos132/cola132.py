"""Cuánto del final identifican los datos previos aun con la curva ideal."""

import numpy as np
from bancos132 import past, ROOT, write, read
from evidencia108 import AXIS


def known():
    rows = read(past.ROOT / "r131/Lecturas.json")
    truth = np.load(past.CACHE / "luz/131.npz")
    bykey = dict(zip(truth["keys"], truth["canonical"]))
    pairs = []
    for h in sorted({r["seed"] for r in rows}):
        rr = {r["slot"]: r for r in rows if r["seed"] == h}
        for a, b in ((0, 6), (2, 7)):
            t = rr[a]["T"]
            assert t == rr[b]["T"]
            first, second = [bykey[rr[i]["key"]] for i in [a, b]]
            prior = AXIS <= t
            delta = abs(first - second)
            pairs.append((t, float(delta[prior].max()), float(delta[~prior].max())))
    pairs = np.array(pairs)

    def summary(sub):
        identical = sub[sub[:, 1] <= 1e-6]
        return dict(
            pairs=len(sub),
            equalBefore=len(identical),
            apartBy5=int((identical[:, 2] > 0.05).sum()),
            medianMaxGap=float(np.median(identical[:, 2])) if len(identical) else None,
        )

    return dict(
        all=summary(pairs),
        middle=summary(pairs[(pairs[:, 0] >= 6) & (pairs[:, 0] < 8)]),
    )


def forecast(d, step):
    # Extrapolar la velocidad de caída logarítmica reciente. Si hay inversión o
    # rebote no se fuerza una tendencia positiva. Sólo historial hasta j.
    earlier = np.take(d, np.maximum(0, np.arange(d.shape[1]) - 4), axis=1)
    rate = np.log(np.maximum(earlier, 1e-8) / np.maximum(d, 1e-8)).clip(0, 5)
    return d * np.exp(-step * 0.25 * rate)


def example():
    t = np.arange(0.5, 9.76, 0.25)
    out = {}
    for t90 in [2.0, 4.0, 6.0, 7.0, 8.0, 9.5]:
        d = 10 ** (-t / t90)
        out[t90] = {
            str(i): float(t90 * np.log10(100 / (100 - i)))
            if t90 * np.log10(100 / (100 - i)) <= 10
            else None
            for i in [90, 95, 99]
        }
        assert abs(forecast(d[None, :], 4)[0, -5] - d[-1]) < 1e-7
    return out


if __name__ == "__main__":
    data = dict(pairs=known(), exponential=example())
    write(ROOT / "r132/Identidad.json", data)
    print(data)
