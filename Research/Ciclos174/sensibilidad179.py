"""Análisis exploratorio postexamen. La política no se modifica. Evaluar todas las ventanas."""

import numpy as np
from datos174 import ROOT, W, read, write, tracked, labels
from decision177 import combine, action, realized, wait
from metricas179 import summary
from reloj178 import summary as distribution


def main():
    rr = tracked(read(ROOT / "Lecturas.json"))
    y, t = labels(rr)
    k = read(ROOT / "Politica.json")
    with np.load(W / "examen179.npz") as archive:
        d = dict(archive)
    p = combine(d, k["cal"])
    act = action(p)
    physical = t + np.array([r["start"] - r["onset"] for r in rr])
    utility = realized(act, t, physical)
    gain, ask = wait(act, k["wait"])
    live = act["action"] > 0
    false = utility == -20
    shadow = dict(
        windows=int(live.size),
        point=int((act["action"] == 1).sum()),
        interval=int((act["action"] == 2).sum()),
        anyPoint=int((act["action"] == 1).any(1).sum()),
        anyFalse=int(false.any(1).sum()),
        falseWindows=int(false.sum()),
        falseInControls=int((false.any(1) & ~np.isfinite(t)).sum()),
    )
    v = utility[:, 2:] - utility[:, :-2]
    shadow.update(
        helped=int((v[ask] > 0).sum()),
        hurt=int((v[ask] < 0).sum()),
        same=int((v[ask] == 0).sum()),
    )
    # El mismo conjunto de admisiones para todos los relojes de esta comparación.
    valid = np.array([r["178"] is not None for r in rr]) & np.isfinite(t)
    clocks = {"lector": np.array([(r["178"] or {}).get("t90", 0) for r in rr])}
    out = {}
    for label, u in [("fisica", d["f"]), ("red", d["n"]), ("mezcla", p)]:
        mean, _, median, peak, _ = distribution(u[:, -1])
        clocks.update({label + "_mediana": median, label + "_ventana": peak})
    for name, z in clocks.items():
        error = abs(z[valid] - t[valid])
        out[name] = dict(
            n=len(error),
            hit=int((error < 0.5).sum()),
            mae=float(error.mean()),
            large=int((error >= 1).sum()),
        )
    # Diferencias de Brier por mano en la misma muestra de perfiles.
    hands = np.unique([r["seed"] for r in rr], return_inverse=True)[1]
    wins = {}
    for label, u in [
        ("fisica", d["f"]),
        ("red", d["n"]),
        ("reloj", np.broadcast_to(k["prior"], p.shape)),
    ]:

        def loss(z):
            c = z.cumsum(2).diagonal(axis1=1, axis2=2)
            return ((c - (y[:, None] <= np.arange(38))) ** 2).mean(1)

        change = np.bincount(hands, weights=loss(p) - loss(u)) / np.bincount(hands)
        wins[label] = dict(
            mejora=int((change < 0).sum()),
            empeora=int((change > 0).sum()),
            media=float(change.mean()),
        )
    z = dict(wait=shadow, clocks=out, hands=wins)
    write(ROOT / "Sensibilidad.json", z)
    print(z)


if __name__ == "__main__":
    main()
