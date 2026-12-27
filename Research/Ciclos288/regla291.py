"""Regla fija de confirmación y calibración temporal por mano."""

import json

import numpy as np
from regla285 import assess

from ajuste289 import ROOT
from persistencia290 import support


def choose(accepted, date, tests, retro, old, ev):
    if not (
        np.isfinite(date).all()
        and np.isfinite(retro).all()
        and all(np.isfinite(x).all() for x in ev.values())
    ):
        raise ValueError("Evidencia no finita")
    spatial, distance, gap, times = support(ev, date)
    # Cambiar solo el requisito regional. Conservar todos los otros vetos.
    regional = "respaldo regional insuficiente"
    if regional not in tests or len(tests) < 10:
        raise ValueError("Faltan comprobaciones de 286")
    possible = np.logical_and.reduce([v for k, v in tests.items() if k != regional])
    assert np.array_equal(accepted, old | (possible & tests[regional]))
    candidate = possible & ~old & (retro[:, 19] > 1)
    confirmed = candidate & spatial & (distance < 0.75) & (gap < 0.50)
    # Rechazar una deriva cromática cuando varias zonas externas la confirman.
    drift = (ev["votes"] >= 2) & (ev["agree"] >= 3) & (ev["drift"] > 0.04)
    keep = (old | confirmed) & ~drift
    why = np.select(
        [drift, old, confirmed, candidate, possible],
        ["deriva", "previa", "adicional", "persistencia", "contraste"],
        default="otros controles",
    )
    return keep, why, times


def calibrate(dates, truth, scale, hands, mask):
    values = abs(dates - truth) / scale
    scores = [values[mask & (hands == h)].max() for h in np.unique(hands[mask])]
    rank = int(np.ceil(0.95 * (len(scores) + 1)))
    if rank > len(scores) or not np.isfinite(scores).all() or not (scale > 0).all():
        raise ValueError("Calibración insuficiente")
    return {
        "hands": len(scores),
        "n": int(mask.sum()),
        "rank": rank,
        "multiplier": float(sorted(scores)[rank - 1]),
    }


def intervals(dates, retro, times, why, calibration):
    radius = np.where(
        dates >= 5.75,
        retro[:, 2] * calibration["late"]["multiplier"],
        calibration["other"]["multiplier"],
    )
    # Conservar también la envolvente de los dos cruces espaciales nuevos.
    lo = np.where(
        why == "adicional", np.minimum(dates - radius, times.min(1)), dates - radius
    )
    hi = np.where(
        why == "adicional", np.maximum(dates + radius, times.max(1)), dates + radius
    )
    return np.maximum(lo, 0), np.minimum(hi, 9.9)


def develop():
    import pickle

    from calibrar262 import counts
    from rutas282 import ROOT as PREVIOUS
    from rutas282 import T, read

    with (T / "dev.pkl").open("rb") as f:
        m, v, n, d, z, hands = pickle.load(f)
    a = m["a"]
    y = a["target"]
    mask = a["g"] != 167
    old = a["admitted"]
    ev = dict(np.load(T.parent / "ciclos288/dev.npz"))
    ok, t, tests, r = assess(m, v, n, d, z, read(PREVIOUS / "Regla285.json"))
    keep, _why, _times = choose(ok, t, tests, r, old, ev)
    late = t >= 5.75
    valid = keep & np.isfinite(y) & ~mask
    calibration = {
        k: calibrate(t, y, scale, hands, valid & group)
        for k, scale, group in [
            ("late", r[:, 2], late),
            ("other", np.ones(len(t)), ~late),
        ]
    }
    spatial, distance, gap, _ = support(ev, t)
    broad = ~old & np.logical_and.reduce(
        [v for k, v in tests.items() if not k.startswith("respaldo reg")]
    )
    steps = {
        "244": old,
        "286": ok,
        "sinRegional": broad,
        "persistencia": broad & spatial,
        "acuerdo": broad & spatial & (distance < 0.75) & (gap < 0.5),
        "altas": keep & ~old,
        "bajas": old & ~keep,
        "292": keep,
    }
    trials = {k: counts(u, t, y, mask) for k, u in steps.items()}
    print(trials, calibration)
    results = {
        "development": trials,
        "calibration": calibration,
        "additionsByHand": len(np.unique(hands[mask & keep & ~old])),
    }
    (ROOT / "Desarrollo291.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    develop()
