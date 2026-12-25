"""El criterio, la selección de brazos y el umbral se ajustan sin abrir exámenes."""

import json
from itertools import product

import numpy as np

from banco596 import HERE, WORK
from decision598 import GROUPS, RULE, combine, decide, evidence, measure, raw


def data(name):
    assert name in ("ajuste", "piloto")
    rows = json.loads((WORK / f"{name}.json").read_text())
    y = np.array([r["verdad"] or 0 for r in rows])
    kind = np.array([r["caso"] for r in rows])
    with np.load(WORK / f"{name}_fis.npz") as f:
        q = dict(f)
    p = np.load(WORK / f"{name}_redes.npy")
    return y, kind, {k: evidence(combine(p, k), q) for k in GROUPS}


def utility(y, kind, t):
    pos = y > 0
    late = kind == "pendiente"
    ctrl = ~pos & ~late
    ok = np.isfinite(t)
    err = np.abs(t - y)
    hit = ok & pos & (err < 0.5)
    # Ponderación balanceada, suavizada con el recuento bruto de alarmas.
    # Un ligero coste por error temporal favorece precisión en caso de empate.
    return 100 * (
        (2 * hit - (ok & pos) - 0.35 * np.where(hit, err, 0)).sum(-1) / pos.sum()
        - 2 * (ok & ctrl).sum(-1) / ctrl.sum()
        - 2 * (ok & late).sum(-1) / late.sum()
        - 0.65 * (ok & ~pos).sum(-1) / pos.sum()
    )


def values(bank, key, rule, cuts):
    y, k, d = bank
    t, s, ok = measure(d[key], rule)
    accept = ok & (s > cuts[:, None])
    return utility(y, k, np.where(accept, t, np.nan))


def report(bank, key, rule):
    y, k, d = bank
    out = {}
    for label, t in [("simple", raw(d[key])), ("comun", decide(d[key], rule))]:
        a = np.isfinite(t)
        pos = y > 0
        late = k == "pendiente"
        out[label] = {
            "cifras": int((pos & a).sum()),
            "aciertos": int(((abs(t - y) < 0.5) & pos).sum()),
            "fp": int((a & ~pos & ~late).sum()),
            "anticipa": int((a & late).sum()),
            "indice": round(float(utility(y, k, t)), 4),
        }
    return out


def calibrate():
    banks = [data(i) for i in ("ajuste", "piloto")]
    best = -np.inf
    cuts = np.round(np.arange(0.16, 1.081, 0.02), 2)
    for mix, sup, margin, sd in product(
        [0.0, 0.25, 0.5], [0.0, 0.20, 0.40], [0.0, 1.2], [0.25, 0.45]
    ):
        rule = {"fisica": mix, "apoyo": sup, "margen": margin, "maximo": sd}
        for key in GROUPS:
            u, v = [values(b, key, rule, cuts) for b in banks]
            # El piloto aporta 16 perfiles, no debe decidir por sí solo la elección.
            a = 0.85 * u + 0.15 * v
            # Preferir franjas de cortes, no máximos de una sola centésima.
            smoothed = np.convolve(a, [0.15, 0.2, 0.3, 0.2, 0.15], "valid")
            j = np.argmax(smoothed)
            if smoothed[j] > best:
                best = smoothed[j]
                winner = {**rule, "corte": float(cuts[j + 2]), "grupo": key}
    return winner, {
        n: {key: report(b, key, winner) for key in GROUPS}
        for n, b in zip(("ajuste", "piloto"), banks)
    }


if __name__ == "__main__":
    win, history = calibrate()
    print(win, flush=True)
    for bank, arms in history.items():
        for key, val in arms.items():
            print(bank, key, *val["comun"].values(), flush=True)
    for path, data in [(RULE, win), (HERE / "Desarrollo598.json", history)]:
        path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
