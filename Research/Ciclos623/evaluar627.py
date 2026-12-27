"""Congelar las decisiones antes de abrir las etiquetas. Cada familia cuenta una vez."""

import csv
import json

import numpy as np
from evaluar612 import load, paired, verify
from evaluar618 import measures

import banco627
import decision626
import swift627
from referencia625 import TEST, WORK

PLAN = {**banco627.PLAN, **swift627.PLAN}
WORLDS = {
    "normal": ("general627", "luz627", "par627", "swift627"),
    "adaptada": ("general627", "tono627", "par627", "swift627"),
}


def data(bank):
    with np.load(WORK / f"{bank}_ref625.npz") as f:
        a = dict(f)
    with np.load(WORK / f"{bank}_625.npz") as f:
        obs = dict(f)
    return a, obs


def stage(test=TEST, rule=decision626):

    for bank in test:
        a, f = data(bank)
        np.save(WORK / f"{bank}_621.npy", a["b"])
        for mode in rule.MODES:
            d = rule.read(a, f, mode)
            if np.any(np.isfinite(d) & (~a["v"] | ~f["ok"])):
                raise ValueError("Fallo de soporte")
            np.save(WORK / f"{bank}_{mode}.npy", d)


def groups(test=TEST, rule=decision626, plan=PLAN, worlds=WORLDS):

    cases = {}
    for bank in test:
        rows, b, _ = load(WORK, bank, "621", plan=plan)
        models = {"621": b}
        for m in rule.MODES:
            d = np.load(WORK / f"{bank}_{m}.npy")
            if m in ("626T", "626S") and np.any(np.isfinite(d) & ~np.isfinite(b)):
                raise ValueError("Rescate fuera del brazo de ampliación")
            verify(rows, d)
            models[m] = d
        cases[bank] = rows, models
    raw, adapted = (worlds[k][1] for k in ("normal", "adaptada"))
    for r, s in zip(cases[raw][0], cases[adapted][0], strict=True):
        if any(r[k] != s[k] for k in ("id", "grupo", "caso", "verdad", "tardio")):
            raise ValueError("Falló el pareado de cámara")
    for name, keys in worlds.items():
        rows = [r for k in keys for r in cases[k][0]]
        models = {m: np.concatenate([cases[k][1][m] for k in keys]) for m in models}
        for d in models.values():
            verify(rows, d)
        cases[name] = rows, models
    return cases


def ablation(bank, rows):
    """Redes 0 y 1, con y sin supervisión de los factores, sin selección de cifras."""
    from scipy.stats import rankdata

    _, f = data(bank)
    y = np.array([r["verdad"] or 0 for r in rows])
    ok = f["ok"] & np.array([not r.get("fallo") for r in rows])
    positive = ok & (y > 0)
    mixed = ok & np.array([r["caso"] == "mixta" for r in rows])
    mask = positive | mixed
    n, k = int(positive.sum()), int(mixed.sum())
    result = {"llegadas": n, "mixtas": k}
    for name in ("simple", "joint"):
        ranks = rankdata(f[name + "Score"][mask])
        area = (ranks[positive[mask]].sum() - n * (n + 1) / 2) / (n * k)
        result[name] = {
            "auc": float(area),
            "mae": float(abs(f[name][positive] - y[positive]).mean()),
        }
    return result


def run(cases, cycle=627, test=TEST):
    results = {}
    with (WORK / f"Resumen{cycle}.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        fields = (
            "n",
            "cifras",
            "estricto",
            "flexible",
            "cobertura",
            "mae",
            "sesgo",
            "comun",
            "maeComun621",
            "maeComun",
            "ganadas",
            "perdidas",
        )
        alarms = (
            "controles",
            "fp",
            "fpNuevo",
            "fpEvitado",
            "tardios",
            "anticipa",
            "anticipaNueva",
            "anticipaEvitada",
            "u2",
        )
        writer.writerow(["serie", "lector", "tramo", *fields, *alarms])
        for k, (rows, models) in cases.items():
            b = models["621"]
            stats = {m: measures(rows, d, b, "621") for m, d in models.items()}
            out = results[k] = {"modelos": stats, "diferencias": {}}
            if k not in WORLDS:
                out["ablacion"] = ablation(k, rows)
            for m, v in stats.items():
                for key, now, avoid in [
                    ("fp", "fpNuevo", "fpEvitado"),
                    ("anticipa", "anticipaNueva", "anticipaEvitada"),
                ]:
                    assert v[key] - stats["621"][key] == v[now] - v[avoid]
                if m != "621":
                    out["diferencias"][m] = paired(rows, models[m], b)
                for tr, r in v["tramos"].items():
                    writer.writerow(
                        [
                            k,
                            m,
                            tr,
                            *[r[i] for i in fields],
                            *[v[i] if tr == "todas" else None for i in alarms],
                        ]
                    )
                full = v["tramos"]["todas"]
                print(
                    k,
                    m,
                    full["cifras"],
                    full["estricto"],
                    round(full["mae"] or 0, 4),
                    v["fp"],
                    v["fpNuevo"],
                    v["anticipa"],
                    v["anticipaNueva"],
                    round(v["u2"], 3),
                    flush=True,
                )
    with (WORK / f"Predicciones{cycle}.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "serie",
                "id",
                "grupo",
                "caso",
                "T90",
                "tardio",
                "fallo",
                *cases["normal"][1],
            ]
        )
        for k in test:
            rows, models = cases[k]
            for i, r in enumerate(rows):
                writer.writerow(
                    [
                        k,
                        r["id"],
                        r["grupo"],
                        r["caso"],
                        r["verdad"],
                        r["tardio"],
                        r.get("fallo"),
                        *[
                            float(d[i]) if np.isfinite(d[i]) else None
                            for d in models.values()
                        ],
                    ]
                )
    (WORK / f"Resultados{cycle}.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    return results


if __name__ == "__main__":
    stage()
    run(groups())
