"""Resultados de cada modo congelado, comparación pareada e incertidumbre por familia."""

import csv
import functools
import json
import operator
from collections import Counter

import numpy as np
from medicion601 import report

from datos602 import PAIRED, WORK
from decision605 import cached, decide, rules, signals
from red604 import rows

EXAMS = (*PAIRED, "transferencia", "swift", "alterno", "historico")
MAIN = "606"


def decisions(name):
    ref, z, p = cached(name)
    outputs = {
        "600": ref["c600"],
        "600estricto": np.where(
            ref["base"] & (ref["score"] > 0.80), ref["net"], np.nan
        ),
    }
    v = np.load(WORK / (name + "_600r.npy"))
    outputs["600R"] = np.where(
        np.minimum(1, ref["score"]) * v > 0.36, ref["c600"], np.nan
    )
    if "c588b" in ref:
        outputs["588B"] = ref["c588b"]
    for key, m in [("general", MAIN), ("selectivo", "606S")]:
        outputs[m] = decide(ref, z, p, rules()[key])
    # Aislar el efecto de la corrección sobre las mismas tomas.
    outputs["sinCorregir"] = np.where(np.isfinite(outputs[MAIN]), ref["net"], np.nan)
    for val in outputs.values():
        assert not np.isfinite(val[~ref["valid"]]).any()
    _, sc, ok, _ = signals(ref, z, p, rules()["general"])
    return outputs, np.where(ok, sc, -np.inf)


def count(mask):
    return int(mask.sum())


def stats(meta, d, b):
    y = np.array([r["verdad"] or 0 for r in meta])
    k = np.array([r["caso"] for r in meta])
    pos = y > 0
    late = k == "pendiente"
    neg = ~(pos | late)
    emit = np.isfinite(d)
    before = np.isfinite(b)
    common = pos & emit & before
    out = report(meta, d)
    out.update(
        fpNuevo=count(neg & emit & ~before),
        fpEvitado=count(neg & ~emit & before),
        anticipaNueva=count(late & emit & ~before),
        anticipaEvitada=count(late & ~emit & before),
        comun=count(common),
        causas=dict(Counter(k[neg & emit].tolist())),
        nuevas=dict(Counter(k[neg & emit & ~before].tolist())),
    )
    for key, t in (("maeComun", d), ("maeComun600", b)):
        out[key] = float(abs(t[common] - y[common]).mean()) if common.any() else None
    a = out["tramos"]["todas"]
    net = 2 * a["estricto"] - a["cifras"]
    out["bruto"] = net - 2 * (out["fp"] + out["anticipa"])
    for w in (1, 2, 4):
        out["u" + str(w)] = 100 * (
            net / a["n"]
            - w * (out["fp"] / out["controles"] + out["anticipa"] / out["tardios"])
        )
    return out


def paired(meta, d, b):
    group = np.array([str(r["grupo"]) for r in meta])
    _, inv = np.unique(group, return_inverse=True)
    y = np.array([r["verdad"] or 0 for r in meta])
    p = y > 0
    late = np.array([r["caso"] == "pendiente" for r in meta])
    neg = ~(p | late)

    def indicators(t):
        e = np.isfinite(t)
        return np.column_stack(
            [p & (abs(t - y) < 0.5), p & e, neg & e, late & e]
        ).astype(float)

    diff = indicators(d) - indicators(b)
    common = p & np.isfinite(b) & np.isfinite(d)
    detail = np.column_stack(
        [diff, p, neg, late, common, np.where(common, abs(d - y) - abs(b - y), 0)]
    )
    cluster = np.array([np.bincount(inv, weights=a) for a in detail.T]).T

    def metric(a):
        h, m, f, l, n, nf, nl, j, s = a.T
        return np.column_stack(
            [
                100 * h / n,
                100 * m / n,
                100 * f / nf,
                100 * l / nl,
                100 * ((2 * h - m) / n - 2 * (f / nf + l / nl)),
                np.divide(s, j, out=np.full_like(s, np.nan), where=j > 0),
            ]
        )

    rng = np.random.default_rng(606)
    trials = []
    for _ in range(20):
        ids = rng.integers(len(cluster), size=(100, len(cluster)))
        trials.append(metric(cluster[ids].sum(1)))
    # Si no hay suficientes familias con cifra común, omitir el intervalo de
    # error emparejado. Un remuestreo sin casos compartidos carece de MAE.
    supported = np.unique(inv[common]).size >= 20
    draws = np.concatenate(trials)
    if not supported:
        draws[:, -1] = 0
    ci = np.nanquantile(draws, [0.025, 0.975], axis=0)
    return {
        k: v.tolist()
        for k, v in zip(
            ("aciertos", "cifras", "fp", "anticipa", "u2", "maeComun"),
            np.vstack([metric(cluster.sum(0)[None]), ci]).T,
            strict=True,
        )
        if k != "maeComun" or supported
    }


def frontier(meta, score, d, old):
    # Diagnóstico retrospectivo del orden. Se conservan juntos todos los empates.
    y = np.array([r["verdad"] or 0 for r in meta])
    pos = y > 0
    neg = ~pos & np.array([r["caso"] != "pendiente" for r in meta])
    order = np.argsort(-score)
    edge = np.r_[score[order][:-1] != score[order][1:], True] & np.isfinite(
        score[order]
    )
    counts = np.column_stack([pos, neg, pos & (abs(y - d) < 0.50), ~pos & ~neg])[
        order
    ].cumsum(0)
    curve = np.vstack([np.zeros((1, 4), int), counts[edge]])
    return {
        k: curve[curve[:, j] <= count((pos if j == 0 else neg) & np.isfinite(old))][
            -1
        ].tolist()
        for j, k in enumerate(["mismasCifras", "mismosFP"])
    }


def evaluate(name, meta, out, score, d):
    results = {m: stats(meta, t, out["600"]) for m, t in out.items()}
    intervals = {
        m: paired(meta, out[MAIN], out[m]) for m in ("600", "588B") if m in out
    }
    for m, v in results.items():
        a = v["tramos"]["todas"]
        print(
            name,
            m,
            a["n"],
            a["cifras"],
            a["estricto"],
            a["flexible"],
            round(a["mae"] or 0, 3),
            v["fp"],
            v["anticipa"],
            v["bruto"],
            round(v["u2"], 2),
        )
    return {
        "modelos": results,
        "diferencias": intervals,
        "orden": frontier(meta, score, d, out["600"]),
    }


def write(results, suffix="606"):
    (WORK / f"Resultados{suffix}.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    with (WORK / f"Resumen{suffix}.csv").open("w", newline="") as f:
        w = None
        for bank, r in results.items():
            for m, a in r["modelos"].items():
                for label, s in a["tramos"].items():
                    row = dict(serie=bank, lector=m, tramo=label, **s)
                    for k, v in a.items():
                        if not isinstance(v, dict):
                            row[k] = v if label == "todas" else None
                    if w is None:
                        w = csv.DictWriter(f, fieldnames=list(row), lineterminator="\n")
                        w.writeheader()
                    w.writerow(row)


def main():
    results = {}
    combined = []
    with (WORK / "Predicciones606.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        cols = ["600", "600estricto", "600R", "588B", "606", "606S", "sinCorregir"]
        w.writerow(["serie", "id", "grupo", "caso", "t90", "tardio", *cols])
        for name in EXAMS:
            if not (WORK / (name + "_risk.npy")).exists():
                if name in ("swift", "historico"):
                    continue
                raise FileNotFoundError(name)
            out, score = decisions(name)
            d = signals(*cached(name), rules()["general"])[0]
            meta = rows(name)
            if name in PAIRED:
                combined.append((meta, out, score, d))
            assert len({r["id"] for r in meta}) == len(meta) == len(d)
            if name == "alterno":
                for v in out.values():
                    np.testing.assert_allclose(
                        v[::8], v[3::8], atol=0.0002, equal_nan=True
                    )
            results[name] = evaluate(name, meta, out, score, d)
            for i, r in enumerate(meta):
                w.writerow(
                    [
                        name,
                        r["id"],
                        r["grupo"],
                        r["caso"],
                        r["verdad"],
                        r.get("tardio"),
                        *[
                            out[k][i] if k in out and np.isfinite(out[k][i]) else None
                            for k in cols
                        ],
                    ]
                )
    results["conjunto"] = evaluate(
        "conjunto",
        functools.reduce(operator.iadd, [a[0] for a in combined], []),
        {m: np.concatenate([a[1][m] for a in combined]) for m in combined[0][1]},
        np.concatenate([a[2] for a in combined]),
        np.concatenate([a[3] for a in combined]),
    )
    write(results)


if __name__ == "__main__":
    main()
