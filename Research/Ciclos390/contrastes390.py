"""Contrastes descriptivos dentro de cada mano, sin cambiar ninguna predicción."""

import csv
import json
from itertools import combinations, product
from pathlib import Path

import numpy as np

from banco390 import GROUPS, design

HERE = Path(__file__).resolve().parent
FACTORS = {
    "family": ("hill", "doble"),
    "light": ("estable", "descenso"),
    "motion": ("0", "1"),
    "crf": ("18", "28"),
}
MODELS = ("anterior", "final")


def score(r, key):
    """Misma definición de acierto estricto y seguridad que en metricas388."""
    side, t, at = (r[key + "_" + f] for f in ("side", "t", "at"))
    if side == "":
        assert not t and not at
        return {}
    assert side in ("-1", "0", "1") and at
    assert (t and 0 <= float(t) <= 10) or (not t and side == "1")
    if not r["T"]:
        return {"controlFP": 1}
    truth = float(r["T"])
    if float(at) + 1e-7 < float(r["start"]) + truth:
        return {"early": 1}
    same = int(side) == (1 if truth >= 8 else -1)
    out = {
        "under": int(side == "-1" and truth >= 8),
        "over": int(side == "1" and truth < 8),
    }
    if t:
        err = float(t) - truth
        out.update(
            valid=1, error=abs(err), bias=err, joint=int(same and abs(err) < 0.5)
        )
    out["useful"] = int(same and (truth >= 8 or out.get("joint", 0)))
    return out


def check(rows):
    """Falla ante cualquier celda faltante, repetida o con otra trayectoria."""
    grid = {}
    expected = set()
    for tag, seeds in GROUPS.items():
        for seed in seeds:
            for family, light, motion, crf in product(
                (*FACTORS["family"], "nula"), *list(FACTORS.values())[1:]
            ):
                for case in ("nula",) if family == "nula" else ("llega", "detenida"):
                    expected.add((str(seed), case, family, light, motion, crf))
    for r in rows:
        idx = tuple(r[f] for f in ("seed", "case", *FACTORS))
        assert idx in expected and idx not in grid
        tag, goal, limit, _, _ = design(int(r["seed"]))
        assert r["tag"] == tag
        if r["case"] == "llega":
            assert abs(float(r["T"]) - goal) < 1e-6
        else:
            assert not r["T"]
        if r["case"] == "detenida":
            assert abs(1 - float(r["limit"]) - limit) < 1e-6
        grid[idx] = r
    assert set(grid) == expected
    assert len({r["key"] for r in rows}) == len(rows)


def groups(rows):
    return {
        "events": [r for r in rows if r["T"]],
        "target": [r for r in rows if r["T"] and float(r["T"]) < 8],
        "late": [r for r in rows if r["T"] and float(r["T"]) >= 8],
        "stops": [r for r in rows if r["case"] == "detenida"],
        "nulls": [r for r in rows if r["case"] == "nula"],
    }


def boot(hands):
    # Mantener juntas las 40 películas de cada mano. Misma muestra para ambos modelos.
    rng = np.random.default_rng(390)
    strata = {}
    for i, h in enumerate(hands):
        tag, goal, *_ = design(int(h))
        strata.setdefault((tag, goal >= 8), []).append(i)
    return np.concatenate(
        [rng.choice(s, (5000, len(s))) for s in strata.values()], axis=1
    )


def blocks(rows, factors):
    grouped = {}
    fixed = [f for f in FACTORS if f not in factors]
    for r in rows:
        idx = tuple(r[f] for f in ("seed", *fixed))
        key = tuple(r[f] for f in factors)
        grouped.setdefault(idx, {})[key] = r
    levels = list(product(*(FACTORS[f] for f in factors)))
    return [[g[k] for k in levels] for _, g in sorted(grouped.items())]


def summarize(block, sample, model, fields):
    sign = np.array([-1, 1] if len(block[0]) == 2 else [1, -1, -1, 1])
    ids = [g[0]["seed"] for g in block]
    values = np.array(
        [[[r[model].get(f, 0) for f in fields] for r in g] for g in block]
    )
    per_block = (values * sign[None, :, None]).sum(axis=1)
    per_hand = per_block.reshape(len(set(ids)), -1, len(fields)).mean(axis=1)
    bounds = np.percentile(per_hand[sample].mean(axis=1) * 100, [2.5, 97.5], axis=0)
    stats = {}
    for j, f in enumerate(fields):
        stats[f] = {
            "counts": values[:, :, j].sum(axis=0).tolist(),
            "pp": round(float(per_hand[:, j].mean()) * 100, 3),
            "interval": bounds[:, j].round(3).tolist(),
            "plus": int((per_block[:, j] > 0).sum()),
            "minus": int((per_block[:, j] < 0).sum()),
        }
    if "valid" in fields and len(sign) == 2:
        both = [g for g in block if all(r[model].get("valid") for r in g)]
        balanced = [
            g for g in both if all(r[k].get("valid") for k in MODELS for r in g)
        ]
        for key, sub in (("common", both), ("commonBothModels", balanced)):
            stats[key] = {
                "n": len(sub),
                "hands": len({g[0]["seed"] for g in sub}),
                **{
                    f: np.mean([[r[model][f] for r in g] for g in sub], 0)
                    .round(6)
                    .tolist()
                    if sub
                    else []
                    for f in ("error", "bias")
                },
            }
    return stats


def compare(rows):
    check(rows)
    rr = [dict(r, **{m: score(r, m) for m in MODELS}) for r in rows]
    result = {"levels": FACTORS, "models": {"anterior": 376, "final": 394}}
    for group, sub in groups(rr).items():
        factors = [f for f in FACTORS if f != "family" or group != "nulls"]
        fields = (
            ["valid", "joint", "useful", "early", "under", "over"]
            if sub[0]["T"]
            else ["controlFP"]
        )
        hands = sorted({r["seed"] for r in sub})
        sample = boot(hands)
        out = {}
        for size in (1, 2):
            for names in combinations(factors, size):
                block = blocks(sub, names)
                out["*".join(names)] = {
                    "blocks": len(block),
                    "hands": len(hands),
                    **{m: summarize(block, sample, m, fields) for m in MODELS},
                }
        result[group] = out
    return result


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    with (HERE / "Evaluacion394.csv").open() as f:
        report = compare(list(csv.DictReader(f)))
    (HERE / "Contrastes390.json").write_text(
        json.dumps(report, indent=1, allow_nan=False) + "\n"
    )
