"""Contrastes del factorial 2 × 2 fijados antes de abrir las dos series de 430."""

import json
from collections import defaultdict

import numpy as np

from metricas430 import HERE, read

ARMS = ("base426", "frontera", "compresion", "ambos")
METRICS = (
    "brier",
    "orden",
    "ambosPositivos",
    "separados",
    "saltoCRF",
    "errorCRF28",
    "errorCRF18",
    "alarma",
    "util",
)


def hand(rows):
    """Una observación por mano y brazo. El corte 0,5 describe la salida neuronal bruta."""
    cases = {
        (r["family"], r["light"], r["motion"], r["case"], r["crf"]): r
        for r in rows
        if r["case"] != "nula"
    }
    assert len(cases) == 16
    keys = sorted({k[:3] for k in cases})
    assert len(keys) == 4
    table = []
    for name in ARMS:
        val = []
        for key in keys:

            def get(c, code, key=key):
                return cases[(*key, c, code)]

            for crf in ("18", "28"):
                a, b = get("llega", crf), get("detenida", crf)
                scores = [float(r[name + "_event"]) for r in (a, b)]
                pair_valid = all(int(r["valid"]) for r in (a, b))
                better, worse = scores
                stats = a["stats"][name]
                val.append(
                    [
                        ((1 - better) ** 2 + worse**2) / 2 if pair_valid else np.nan,
                        float(better > worse)
                        if pair_valid and abs(better - worse) > 1e-5
                        else (0.5 if pair_valid else np.nan),
                        int(min(scores) >= 0.5) if pair_valid else np.nan,
                        int(better >= 0.5 > worse) if pair_valid else np.nan,
                        np.nan,
                        np.nan,
                        np.nan,
                        int(b["stats"][name].get("fp", 0)),
                        int(stats.get("useful", 0)),
                    ]
                )
            for case in ("llega", "detenida"):
                r, s = get(case, "18"), get(case, "28")
                if int(r["valid"]) and int(s["valid"]):
                    i = 0 if case == "llega" else 1
                    val[-2 + i][4] = abs(
                        float(s[name + "_event"]) - float(r[name + "_event"])
                    )
                    label = 1 - i
                    val[-2 + i][5] = (float(s[name + "_event"]) - label) ** 2
                    val[-2 + i][6] = (float(r[name + "_event"]) - label) ** 2
        v = np.asarray(val)
        table.append(np.nanmean(v, axis=0))
    return np.array(table)


def contrast(vals):
    """Orden de brazos fijo. Las métricas de coste mejoran al disminuir."""
    return {
        "frontera": (
            vals[..., 1, :] + vals[..., 3, :] - vals[..., 0, :] - vals[..., 2, :]
        )
        / 2,
        "compresion": (
            vals[..., 2, :] + vals[..., 3, :] - vals[..., 0, :] - vals[..., 1, :]
        )
        / 2,
        "interaccion": vals[..., 3, :]
        - vals[..., 1, :]
        - vals[..., 2, :]
        + vals[..., 0, :],
    }


def summarize(rows):
    groups = defaultdict(list)
    strata = defaultdict(list)
    for r in rows:
        groups[r["seed"]].append(r)
    for _, rr in sorted(groups.items()):
        assert len(rr) == 20
        strata[rr[0]["tag"], rr[0]["band"]].append(hand(rr))
    assert len(strata) == 8 and all(len(v) == 6 for v in strata.values())
    rng = np.random.default_rng(430)
    vals = np.stack(list(strata.values()))
    mean = vals.mean(axis=(0, 1))
    samples = np.zeros((10000, len(ARMS), len(METRICS)))
    for v in vals:
        samples += v[rng.integers(6, size=(len(samples), 6))].mean(1) / 8
    boot = contrast(samples)
    return {
        "arm": {
            k: dict(zip(METRICS, m.tolist(), strict=True))
            for k, m in zip(ARMS, mean, strict=True)
        },
        "effects": {
            k: {
                label: {
                    "change": float(d),
                    "interval": np.percentile(boot[k][:, i], [2.5, 97.5]).tolist(),
                }
                for i, (label, d) in enumerate(zip(METRICS, q, strict=True))
            }
            for k, q in contrast(mean).items()
        },
        "valid": sum(int(r["valid"]) for r in rows if r["case"] != "nula"),
    }


if __name__ == "__main__":
    result = summarize(read())
    (HERE / "Factorial430.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
