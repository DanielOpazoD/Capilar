"""Segunda hipótesis tras los cuatro controles erróneos de 580. No modifica 580."""

import numpy as np

from decision579 import combine
from observacion576 import WORK


def select(s, q, net, tail):
    # Una huella suave puede ser admisible si el cambio de fase explica mejor
    # la señal que cualquiera de 24 desplazamientos de luz con frecuencia distinta.
    fine = (s["S"] > 1.65) & (s["difference"] > -7)
    phase = s["difference"] > 2
    texture = (s["sustained"] < 0.075) & (s["drift"] < 0.075) & (s["noise"] < 0.09)
    d = net["d"]
    if not tail:
        accept = np.isfinite(net["time"])
        estimate = net["time"]
    else:
        # Sin necesidad de elegir entre dos correcciones del nivel basal.
        accept = (
            (q["amp"] > 0.27)
            & (q["tex"] > 0.001)
            & (d > 0)
            & (d < 8)
            & (q["d"] < 8)
            & (q["d"] > 0)
            & (q["tail"] > 6)
            & (q["below"] < 0.099)
            & (q["noise"] < 0.06)
            & (q["score"] > 0.40)
            & (net["sd"] < 0.17)
            & (abs(d - q["d"]) < 0.50)
            & (net["rank"] > 0.90)
            & (q["delta"] < 0.30)
        )
        estimate = 0.65 * d + 0.35 * q["d"]
    checks = [
        ("sin acuerdo temporal", q["valid"] & accept),
        ("luz plausible", fine | phase),
        ("textura inestable", texture),
    ]
    reason = np.select(
        [~v for k, v in checks], [k for k, v in checks], default="candidata"
    )
    return {"time": np.where(reason == "candidata", estimate, np.nan), "reason": reason}


def run(name):
    a = dict(np.load(WORK / f"{name}_decisiones.npz"))
    out = {}
    states = []
    for i, t in enumerate(("8", "10")):
        q = dict(np.load(WORK / f"{name}_{i}experto.npz"))
        s = dict(np.load(WORK / f"{name}_{i}luz.npz"))
        net = {
            "time": a["solo10" if i else "c579"],
            "rank": a["indice" + t],
            "sd": a["dispersion" + t],
            "d": a["neuronal" + t],
        }
        v = select(s, q, net, i)
        states.append(v)
        out["causa" + t] = v["reason"]
        out.update({k + t: arr for k, arr in s.items()})
    with np.load(WORK / f"{name}_x.npz") as f:
        long = f["largo"]
        same = (long[:, :81] == f["x"]).all((1, 2)) & np.isfinite(long).all((1, 2))
    out["c581"] = np.where(
        np.where(a["confirmacion"] == 8, out["S8"], out["S10"]) >= 1.5,
        a["c580"],
        np.nan,
    )
    out["inicio582"] = states[0]["time"]
    out["c582"], out["segundo582"] = combine(states[0], states[1], same)
    np.savez(WORK / f"{name}_segunda.npz", **out)


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        run(name)
