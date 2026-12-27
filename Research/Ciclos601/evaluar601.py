"""Auditoría de tiempos y probabilidades sin retroalimentar las decisiones."""

import argparse
import csv
import json
from collections import Counter

import numpy as np
from banco596 import WORK as PREV
from evaluar599 import PAIRED

from confianza601 import CLASSES, calibrated, inputs, targets
from datos601 import HERE, WORK, camera, optical
from medicion601 import NEAR, calibration, report, scalar

NEW = {"examen": ("examen",), "dificil": ("dificil",), "alterno": ("alterno",)}
OLD = {"original": PAIRED, "replica": ("segunda",), "swift": ("swift", "confirmacion")}
DETAIL = [
    "serie",
    "modelo",
    "id",
    "familia",
    "caso",
    "clase",
    "referencia_s",
    "estimacion_s",
    "cerca8",
    "estado",
    "sesgo_s",
    "error_s",
    "margen_s",
    "estricto",
    "flexible",
    "perdida",
    "credito",
    "tardio_s",
    "adelanto_s",
    "valida",
    "p_tejido",
    "p_cruce",
    "p_parcial",
    "p_tardio",
    "p_optico",
]


def historical_crossing(name, seed, truth):
    # Solo tras emitir una cifra en una recuperación posterior a 8 s.
    rng = np.random.default_rng([596, seed])
    phone, hard = rng.random() < 0.56, rng.random() < 0.30
    if name in ("camara", "optico", "dificil"):
        if name != "dificil":
            phone = name == "camara"
        hard = name == "dificil"
    fam = (camera if phone else optical)(seed, shift=hard)
    assert fam[0][1] == truth and fam[7][0] == "pendiente"
    f = fam[7][2]
    assert f[80] < 0.9 and np.all(np.diff(f) >= 0)
    return float(np.interp(0.90, f, np.arange(101) / 10)) if f[-1] >= 0.9 else None


def batch(key, model):
    here = WORK if key in NEW else PREV
    names = (NEW | OLD)[key]
    rows, arrays = [], []
    for name in names:
        x, d, v, raw = inputs(name, model, here)
        p = calibrated(model, x, v)
        block = json.loads((here / f"{name}.json").read_bytes())
        if key in ("original", "replica"):
            for i, r in enumerate(block):
                if r["caso"] == "pendiente" and np.isfinite(d[i]):
                    r["tardio"] = historical_crossing(
                        name, r["grupo"], block[i - 7]["verdad"]
                    )
        if key == "swift":
            trials = json.loads((here / name / "camara600/pruebas.json").read_bytes())
            times = {r["file"]: r["d"] for r in trials if r["kind"] == "pendiente"}
            for row in block:
                row["tardio"] = times.get(row["id"])
        assert len(block) == len(p)
        rows.extend(block)
        arrays.append((p, d, v, raw))
    assert len(rows) == len({r["id"] for r in rows})
    return (rows, *(np.concatenate(a) for a in zip(*arrays, strict=True)))


def historical(key, model, r):
    old = HERE.parent / "Ciclos596"
    initial = json.loads((old / "Resultados600.json").read_bytes())["bancos"]
    replica = json.loads((old / "Confirmacion600.json").read_bytes())
    banks = {
        "original": [initial["pareados"]],
        "replica": [replica["segunda"]],
        "swift": [initial["swift"], replica["confirmacion"]],
    }[key]
    ref = [a["modelos"]["c" + model.lower()] for a in banks]
    for field in ("fp", "anticipa", "controles", "pendientes"):
        assert r["tardios" if field == "pendientes" else field] == sum(
            a[field] for a in ref
        )
    for band, s in r["tramos"].items():
        previous = "llegadas" if band == "todas" else band
        for field, prev in (("n", "n"), ("cifras", "cifras"), ("estricto", "aciertos")):
            if previous in ref[0]:
                assert s[field] == sum(a[previous][prev] for a in ref)
        if s["cifras"] and previous in ref[0]:
            assert (
                abs(
                    s["mae"]
                    - sum(
                        (a[previous]["mae"] or 0) * a[previous]["cifras"] for a in ref
                    )
                    / s["cifras"]
                )
                < 1e-7
            )


def detail(key, model, rows, p, d, v, y, w):
    for row, probs, t, ok, cl in zip(rows, p, d, v, y, strict=True):
        item = {
            "serie": key,
            "modelo": model,
            "id": row["id"],
            "familia": row["grupo"],
            "caso": row["caso"],
            "clase": CLASSES[cl],
            "referencia_s": row["verdad"],
            "estado": "sin cifra",
            "valida": int(ok),
            "tardio_s": row.get("tardio"),
        }
        if ok:
            item.update(
                p_tejido=1 - probs[3],
                **{"p_" + a: b for a, b in zip(CLASSES, probs, strict=True)},
            )
        if np.isfinite(t):
            item.update(estimacion_s=t, cerca8=int(t >= NEAR))
            if cl == 0:
                item.update(scalar(row["verdad"], t))
                item["estado"] = (
                    "estricto"
                    if item["estricto"]
                    else "solo flexible"
                    if item["flexible"]
                    else "fuera"
                )
            elif cl == 2:
                item["estado"] = "anticipación"
                if row.get("tardio"):
                    item["adelanto_s"] = row["tardio"] - t
            else:
                item["estado"] = "falso positivo"
        w.writerow(item)


def paired_brier(p, raw, valid, y, family):
    # La diferencia Brier se estima por familia, conservando todos sus escenarios juntos.
    _, idx = np.unique(family, return_inverse=True)
    n = np.bincount(idx[valid], minlength=idx.max() + 1)
    truth = (y[valid] == 0).astype(float)
    diff = (p[valid, 0] - truth) ** 2 - (np.clip(raw[valid], 0, 1) - truth) ** 2
    sums = np.bincount(idx[valid], weights=diff, minlength=len(n))
    rng = np.random.default_rng(60108)
    trials = []
    for _ in range(20):
        ii = rng.integers(len(n), size=(100, len(n)))
        trials.extend(sums[ii].sum(1) / n[ii].sum(1))
    return {
        "diferencia": float(diff.mean()),
        "intervalo95": np.quantile(trials, [0.025, 0.975]).tolist(),
    }


def evaluate(key, model, w):
    rows, p, d, v, raw = batch(key, model)
    y = targets(rows)
    r = report(rows, d)
    family = np.array([a["grupo"] for a in rows])
    r.update(
        familias=len(set(family)),
        secuencias=len(rows),
        invalidas=int((~v).sum()),
        fpParcial=int(((y == 1) & np.isfinite(d)).sum()),
        fpOptico=int(((y == 3) & np.isfinite(d)).sum()),
        causas=dict(
            Counter(
                row["caso"]
                for row, c, t in zip(rows, y, d, strict=True)
                if c in (1, 3) and np.isfinite(t)
            )
        ),
    )
    assert r["fp"] == r["fpParcial"] + r["fpOptico"]
    if key in OLD:
        historical(key, model, r)
    r["confianza"] = calibration(p, raw, y, v, d)
    r["comparacionBrier"] = paired_brier(p, raw, v, y, family)
    detail(key, model, rows, p, d, v, y, w)
    s = r["tramos"]["todas"]
    print(
        key,
        model,
        s["n"],
        s["cifras"],
        s["estricto"],
        s["flexible"],
        r["fp"],
        r["anticipa"],
    )
    return r


def main(previous):
    results = {}
    with (WORK / "Predicciones601.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=DETAIL, lineterminator="\n")
        w.writeheader()
        for key in NEW | OLD if previous else NEW:
            models = ["600"] if key in ("swift", "alterno") else ["600", "588B"]
            results[key] = {m: evaluate(key, m, w) for m in models}
    (WORK / "Resultados601.json").write_text(
        json.dumps(results, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    with (WORK / "Resumen601.csv").open("w", newline="") as f:
        writer = None
        for key, models in results.items():
            for m, r in models.items():
                for band, s in r["tramos"].items():
                    item = dict(serie=key, modelo=m, tramo=band, **s)
                    for col in (
                        "familias",
                        "secuencias",
                        "invalidas",
                        "controles",
                        "fp",
                        "fpParcial",
                        "fpOptico",
                        "tardios",
                        "anticipa",
                        "anticipaConReferencia",
                        "adelantoMenor05",
                        "cerca8",
                        "anticipaCerca8",
                        "fpCerca8",
                    ):
                        item[col] = r[col] if band == "todas" else None
                    if not writer:
                        writer = csv.DictWriter(
                            f, fieldnames=list(item), lineterminator="\n"
                        )
                        writer.writeheader()
                    writer.writerow(item)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--con-historicos", action="store_true")
    main(parser.parse_args().con_historicos)
