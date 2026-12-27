"""Resultados por toma, serie y códec. Incertidumbre por mano, nunca por fotograma."""

import csv
import json

import numpy as np
from evaluar562 import score, take

from lotes564 import HERE, TEST


def average(values):
    return float(np.mean(values)) if len(values) else None


def quantiles(a):
    return np.quantile(a, [0.5, 0.95]).tolist() if len(a) else None


def timing(d, k):
    delta = d[k] - d["y"]
    return dict(
        n=len(delta),
        mae=average(abs(delta)),
        sesgo=average(delta),
        cerca=int((abs(delta) < 0.5).sum()),
        acumulado=quantiles(abs(delta)),
    )


def compare(d):
    keys = [
        "estimate",
        "memory",
        "tiempo0",
        "tiempo1",
        "tiempo2",
        "tiempo3",
        "tiempo",
        "esperanza",
        "time568",
    ]
    out = {k: timing(d, k) for k in keys}
    out["siete"] = dict(
        mae=average(abs(d["y"] - 7)), cerca=int((abs(d["y"] - 7) < 0.5).sum())
    )
    groups = np.unique(d["seed"])
    out["manos"] = len(groups)
    if len(groups):
        g = np.random.default_rng(568090)
        idx = g.integers(len(groups), size=(5000, len(groups)))
        for base in ["estimate", "memory"]:
            change = abs(d["time568"] - d["y"]) - abs(d[base] - d["y"])
            byhand = np.array([change[d["seed"] == s].mean() for s in groups])
            out["ICvs" + base] = np.quantile(
                byhand[idx].mean(1), [0.025, 0.975]
            ).tolist()
    return out


def decisions(d):
    visible = d["visible"]
    slow = visible & (d["y"] >= 6)
    results = {}
    for method in ["pred", "predR", "pred568"]:
        r = score(d, method)
        sent = np.isfinite(d[method])
        right = sent & visible & d["anatomy"] & (abs(d[method] - d["y"]) < 0.5)
        r["latenciaMedianaP95"] = quantiles(8.0 - d["y"][right])
        r["latenciaLentaMedianaP95"] = quantiles(8.0 - d["y"][right & slow])
        r["fallosNuevosVs562R"] = int((sent & ~right & ~np.isfinite(d["predR"])).sum())
        r["perdidasVs562R"] = int(
            (
                ~right
                & np.isfinite(d["predR"])
                & visible
                & d["anatomy"]
                & (abs(d["predR"] - d["y"]) < 0.5)
            ).sum()
        )
        i = np.flatnonzero(slow)
        if len(i) and np.max(i) + 3 < len(sent):
            assert (d["seed"][i] == d["seed"][i + 3]).all() and (
                d["case"][i + 3] == "detenida"
            ).all()
            r["lentosConGemeloRechazado"] = int((right[i] & ~sent[i + 3]).sum())
        results[method] = r
    return results


def latency(d):
    # Evidencia mínima sostenida en tres muestras sucesivas, asignada al último
    # cuadro utilizado. Se cuentan los avisos prematuros aunque luego desaparezcan.
    mask = (d["seriecruce"] >= 0.75) & (d["seriepausa"] <= 0.25)
    holds = mask[:, 2:] & mask[:, 1:-1] & mask[:, :-2]
    first = (np.argmax(holds, 1) + 4) / 5 - d["dt"]
    alive = holds.any(1) & (first <= 8 + 1e-6)
    slow = d["visible"] & (d["y"] >= 6)
    true = slow & alive & (first >= d["y"] - 1e-6)
    return dict(
        coinciden=int(true.sum()),
        antes=int((slow & alive & ~true).sum()),
        sinAviso=int((slow & ~alive).sum()),
        controlesConAviso=int((d["control"] & alive).sum()),
        latenciaMedianaP95=quantiles((first - d["y"])[true]),
    )


def summarize(d):
    visible = d["visible"]
    slow = visible & (d["y"] >= 6)
    prelim = slow & d["eligible568"]
    e = d["time568"]
    good = prelim & d["anatomy"] & (abs(e - d["y"]) < 0.5)
    by = {}
    for codec in [0, 18, 28]:
        sub = take(d, d["crf"] == codec)
        ix = sub["visible"] & (sub["y"] >= 6)
        by[codec] = dict(
            lentos=compare(take(sub, ix)),
            cifras={k: score(sub, k) for k in ["pred", "predR", "pred568"]},
        )
    return dict(
        n=len(e),
        manos=len(set(d["seed"])),
        cifras=decisions(d),
        todo=compare(take(d, visible)),
        lentos=compare(take(d, slow)),
        codificacion=by,
        exploratoria=latency(d),
        filtro=dict(
            elegiblesLentos=int(prelim.sum()),
            conTiempoYTejidoCorrecto=int(good.sum()),
            controlesElegibles=int((d["control"] & d["eligible568"]).sum()),
        ),
    )


def verdict(d):
    outputs = [v["cifras"]["pred568"] for k, v in d.items() if k in TEST]
    return all(
        x["fp"]
        == x["anticipadas"]
        == x["tejidoIncorrecto"]
        == x["errorGrande"]
        == x["perdidasVs562R"]
        == 0
        for x in outputs
    ) and all(
        d[k]["cifras"]["pred568"]["lentosConGemeloRechazado"]
        > d[k]["cifras"]["predR"]["aciertosLentos"]
        for k in ["norte", "sur"]
    )


def run():
    with np.load(HERE / "Examen568.npz", allow_pickle=False) as f:
        d = dict(f)
    assert len(d["id"]) == len(set(d["id"])) == 1584 and len(set(d["seed"])) == 176
    assert not np.any(d["visible"] & (d["y"] > 8))
    assert (d["cut"] == 8).all() and (d["end"] <= 8.00001).all()
    out = {k: summarize(take(d, d["panel"] == k)) for k in TEST}
    out["principal"] = summarize(take(d, d["panel"] != "bifurca"))
    out["promover"] = verdict(out)
    cols = [
        "panel",
        "id",
        "seed",
        "case",
        "crf",
        "light",
        "motion",
        "glove",
        "neighbor",
        "y",
        "visible",
        "anatomy",
        "estimate",
        "memory",
        "tiempo",
        "time568",
        "pred",
        "predR",
        "pred568",
        "eligible568",
        "confidence",
        "cruce",
        "pausa",
        "sd",
    ]
    with (HERE / "Tomas568.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        for row in zip(*(d[k] for k in cols), strict=True):
            w.writerow(
                [
                    ""
                    if k == "y" and v == 0
                    else (round(float(v), 6) if np.isfinite(v) else "")
                    if isinstance(v, np.floating)
                    else v
                    for k, v in zip(cols, row, strict=True)
                ]
            )
    (HERE / "Resultados568.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print("Promover", out["promover"])
    for k in [*TEST, "principal"]:
        q = out[k]
        print(
            k,
            "lentos",
            [
                (a, round(q["lentos"][a]["mae"], 3), q["lentos"][a]["cerca"])
                for a in ("estimate", "memory", "time568")
            ],
            "aciertos, fp, anticipaciones, error",
            [
                (
                    a,
                    r["aciertos"],
                    r["aciertosLentos"],
                    r["fp"],
                    r["anticipadas"],
                    r["errorGrande"],
                )
                for a, r in q["cifras"].items()
            ],
        )


if __name__ == "__main__":
    run()
