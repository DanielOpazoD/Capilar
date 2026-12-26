"""Evaluación pareada por familia. El banco de tono no se cuenta dos veces."""

import csv
import json

import numpy as np
from evaluar612 import load, paired, stats, verify

from banco618 import BANKS, WORK

PLAN = {**BANKS, "tono618": BANKS["luz618"]}
MODELS = ("618", "617T", "617S", "617B")


def measures(rows, d, b, ref="612R"):
    a = stats(rows, d, b)
    for data in [a, *a["tramos"].values()]:
        for key in ("maeComun", "sesgoComun"):
            data[key + ref] = data.pop(key + "607")
    return a


def sample_metrics(rows, bank):
    with np.load(WORK / f"{bank}_616.npz") as cache:
        f = dict(cache)
    y = np.asarray([r["verdad"] or 0.0 for r in rows])
    ok = np.array([not r.get("fallo") for r in rows])
    positive = ok & (y > 0)
    mixed = ok & np.asarray([r["caso"] == "mixta" for r in rows])
    # Evaluar separación llegada/mixta sin un corte elegido tras ver la prueba.
    from scipy.stats import rankdata

    out = {"n": int(positive.sum()), "mixtas": int(mixed.sum())}
    for m in ["flat", "spatial"]:
        score = f[m + "Score"]
        selected = positive | mixed
        ranks = rankdata(score[selected])
        n = int(positive.sum())
        auc = (ranks[positive[selected]].sum() - n * (n + 1) / 2) / (
            n * int(mixed.sum())
        )
        out[m] = {
            "mae": float(np.mean(abs(f[m][positive] - y[positive]))),
            "auc": float(auc),
        }
    return out


def prepare():
    from decision617 import read

    for bank in PLAN:
        with np.load(WORK / f"{bank}_607.npz") as a:
            t, s, v = a["t"], a["score"], a["valid"]
        with np.load(WORK / f"{bank}_indicadores.npz") as f:
            o = dict(f)
        with np.load(WORK / f"{bank}_616.npz") as f:
            n = dict(f)
        for mode in MODELS:
            d = read(t, s, v, o, n, mode)
            assert not np.any(np.isfinite(d[~v]))
            np.save(WORK / f"{bank}_{mode}.npy", d)


def sets():
    res = {}
    for bank in PLAN:
        rows, b, _ = load(WORK, bank, "612R", plan=PLAN)
        models = {"612R": b}
        for m in MODELS:
            d = np.load(WORK / f"{bank}_{m}.npy")
            verify(rows, d)
            if m in ("617S", "617T") and np.any(np.isfinite(d) & ~np.isfinite(b)):
                raise ValueError("Rescate indebido")
            models[m] = d
        res[bank] = rows, models
    allrows = [r for bank in BANKS for r in res[bank][0]]
    pool = {m: np.concatenate([res[k][1][m] for k in BANKS]) for m in models}
    for d in pool.values():
        verify(allrows, d)
    res["total"] = allrows, pool
    return res


def compare(inputs):
    out = {"lector": "618"}
    for bank, (rows, pred) in inputs.items():
        b = pred["612R"]
        metrics = {m: measures(rows, d, b) for m, d in pred.items()}
        for m, a in metrics.items():
            if a["fp"] - metrics["612R"]["fp"] != a["fpNuevo"] - a["fpEvitado"]:
                raise ValueError("Cambio incoherente")
            main = a["tramos"]["todas"]
            print(
                bank,
                m,
                main["cifras"],
                main["estricto"],
                round(main["mae"] or 0, 4),
                a["fp"],
                a["fpNuevo"],
                a["fpEvitado"],
                a["anticipa"],
                a["anticipaNueva"],
                flush=True,
            )
        out[bank] = {
            "modelos": metrics,
            "diferencias": {"612R": paired(rows, pred["618"], b)},
        }
        if bank != "total":
            out[bank]["ablacion"] = sample_metrics(rows, bank)
    out["total"]["series"] = list(BANKS)
    out["total"]["completa"] = True
    r1, light = inputs["luz618"]
    r2, tone = inputs["tono618"]
    if any(
        (a["id"], a["caso"], a["verdad"]) != (b["id"], b["caso"], b["verdad"])
        for a, b in zip(r1, r2, strict=True)
    ):
        raise ValueError("No corresponden las mismas escenas")
    out["tono618"]["cambioCamara"] = {
        m: measures(r1, tone[m], light[m], "Luz") for m in ("618", "612R")
    }
    return out


def save(inputs, out):
    (WORK / "Resultados618.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    with (WORK / "Resumen618.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "serie",
                "modelo",
                "tramo",
                "recuperaciones",
                "cifras",
                "aciertos",
                "flexibles",
                "cobertura_pct",
                "mae_s",
                "sesgo_s",
                "comunes",
                "mae_comun_s",
                "mae_base_comun_s",
                "controles",
                "fp",
                "fp_nuevos",
                "fp_evitados",
                "tardios",
                "anticipa",
                "anticipa_nueva",
            ]
        )
        for k in inputs:
            for m, a in out[k]["modelos"].items():
                for tr, x in a["tramos"].items():
                    w.writerow(
                        [
                            k,
                            m,
                            tr,
                            *[
                                x[z]
                                for z in (
                                    "n",
                                    "cifras",
                                    "estricto",
                                    "flexible",
                                    "cobertura",
                                    "mae",
                                    "sesgo",
                                    "comun",
                                    "maeComun",
                                    "maeComun612R",
                                )
                            ],
                            *[
                                a[z] if tr == "todas" else None
                                for z in (
                                    "controles",
                                    "fp",
                                    "fpNuevo",
                                    "fpEvitado",
                                    "tardios",
                                    "anticipa",
                                    "anticipaNueva",
                                )
                            ],
                        ]
                    )
    with (WORK / "Predicciones618.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "serie",
                "incluirEnTotal",
                "id",
                "grupo",
                "caso",
                "T90",
                "tardio",
                "612R",
                *MODELS,
            ]
        )
        for bank in PLAN:
            rows, p = inputs[bank]
            for i, r in enumerate(rows):
                w.writerow(
                    [
                        bank,
                        bank in BANKS,
                        r["id"],
                        r["grupo"],
                        r["caso"],
                        r["verdad"],
                        r["tardio"],
                        *[
                            float(d[i]) if np.isfinite(d[i]) else None
                            for d in p.values()
                        ],
                    ]
                )


if __name__ == "__main__":
    prepare()
    inputs = sets()
    save(inputs, compare(inputs))
