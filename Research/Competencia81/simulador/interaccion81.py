"""Diferencias de diferencias y remuestreo estratificado por cámara completa."""

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "build" / "r81"


def describe(rows):
    hands = [r for r in rows if r["geometry"]]
    strata = tuple(
        np.flatnonzero([r["camera"] == cam for r in hands])
        for cam in ("examen", "replica")
    )
    rng = np.random.default_rng(8177)
    draws = np.hstack([rng.choice(idx, size=(10000, len(idx))) for idx in strata])

    def ci(d):
        lo, hi = np.quantile(d[draws].mean(1), [0.025, 0.975])
        return dict(
            mean=float(d.mean()),
            median=float(np.median(d)),
            interval=[float(lo), float(hi)],
            positive=int((d > 0).sum()),
            negative=int((d < 0).sum()),
        )

    out = dict(n=len(hands), draws=len(draws))
    for key in ("d18_delta_green", "d18_green", "d18_near_ceiling_r"):
        arms = [(1.0, 1.0), (4.5, 1.0), (1.0, 2.1), (4.5, 2.1)]
        values = [
            {(q["tissue"], q["exposure"]): q["metrics"][key] for q in r["rows"]}
            for r in hands
        ]
        base, signal, light, both = np.array(
            [[record[arm] for arm in arms] for record in values]
        ).T
        out[key] = dict(
            signal=ci(signal - base),
            light=ci(light - base),
            signalAtHighGain=ci(both - light),
            interaction=ci((both - light) - (signal - base)),
        )
    return out


if __name__ == "__main__":
    r = describe(json.loads((ROOT / "factorial" / "banco.json").read_text()))
    (HERE / "Interaccion.json").write_text(
        json.dumps(r, allow_nan=False, indent=1) + "\n"
    )
