"""Resultados pareados por archivo. Cada mano es una unidad de remuestreo."""

from collections import defaultdict
import json
import numpy as np
from metricas490 import TAGS, compare, intervals, mark, auc
from rutas502 import HERE


def target(r):
    return 8 <= (r["T"] or 0) <= 8.5


def groups(rows):
    g = defaultdict(list)
    for r in rows:
        t = r["T"]
        category = "control" if not t else "objetivo" if target(r) else "resto"
        for k in [
            "total",
            category,
            r["tag"],
            r["tag"] + "_" + category,
            "crf" + str(r["crf"]) + "_" + category,
        ]:
            g[k].append(r)
        if t:
            g["llegadas"].append(r)
            if not target(r):
                g[
                    "previas" if t < 7.5 else "adyacentes" if t < 8 else "posteriores"
                ].append(r)
            else:
                for key in [
                    "motion",
                    "light",
                    "glove",
                    "neighbor",
                    "contrast",
                    "family",
                ]:
                    g[key + "_" + str(r[key])].append(r)
            if t in [7.5, 8, 8.5]:
                g["exacto" + str(float(t))].append(r)
        else:
            g[r["case"]].append(r)
    return g


def overview(rows, k):
    d = compare(rows, k, "496")
    d.update(
        precision=d["useful"] / d["anyPositive"] if d["anyPositive"] else None,
        response=d["anyPositive"] / d["positive"] if d["positive"] else None,
        yieldRate=d["useful"] / d["positive"] if d["positive"] else None,
        newAnswers=sum(bool(r["T"] and r[k] and not r["496"]) for r in rows),
        lostAnswers=sum(bool(r["T"] and r["496"] and not r[k]) for r in rows),
    )
    return d


def criteria(summary, k="502"):
    a, b = [summary["objetivo"][j] for j in ("496", k)]
    base, candidate = [summary["total"][j] for j in ("496", k)]
    return dict(
        moreCorrect=b["correctLong"] > a["correctLong"],
        betterPrecision=b["precision"] is not None
        and a["precision"] is not None
        and b["precision"] > a["precision"],
        coverage=b["anyPositive"] >= a["anyPositive"],
        gain=candidate["useful"] > base["useful"],
        elsewhere=summary["resto"][k]["useful"] >= summary["resto"]["496"]["useful"],
        noNewFP=candidate["new_fp"] == 0,
        side=candidate["wrong"] <= base["wrong"],
    )


def deltas(rows, k):
    """Intervalos de la diferencia en cobertura y precisión en el tramo principal."""
    rng = np.random.default_rng(502)
    mat = 0
    for tag in TAGS:
        s = [r for r in rows if r["tag"] == tag]
        blocks = []
        for seed in sorted({r["seed"] for r in s}):
            chunk = [r for r in s if r["seed"] == seed]

            def part(j):
                return [
                    sum(mark(r, r[j])["useful"] for r in chunk),
                    sum(bool(r[j]) for r in chunk),
                    len(chunk),
                ]

            blocks.append([part(k), part("496")])
        mat += np.array(blocks)[
            rng.integers(len(blocks), size=(10000, len(blocks)))
        ].sum(1)
    out = {}
    for name, num, den in [
        ("precision", 0, 1),
        ("response", 1, 2),
        ("yieldRate", 0, 2),
    ]:
        m = mat[mat[:, :, den].min(1) > 0]
        rates = m[:, :, num] / m[:, :, den]
        out[name] = dict(
            n=len(m),
            ci=np.percentile(rates[:, 0] - rates[:, 1], [2.5, 97.5]).tolist()
            if len(m)
            else None,
        )
    return out


def discriminate(rows):
    # ¿El orden de las puntuaciones resuelve el evento y el lado del límite?
    g = [r for r in rows if r["valid"]]
    a = [r for r in g if 7.5 <= (r["T"] or 0) <= 8.5]
    out = {}
    for k in ("dual", "risk", "neural", "error", 0, 1, 2, 3):

        def score(r, side):
            if isinstance(k, int):
                return r["neural"]["arms"][k][int(side)]
            if k == "error":
                return r["neural"]["errorLate" if side else "errorEvent"]
            return r[k]["late" if side else "event"]

        out[str(k)] = dict(
            event=auc([bool(r["T"]) for r in g], [score(r, False) for r in g]),
            side=auc([r["T"] >= 8 for r in a], [score(r, True) for r in a]),
        )
    return out


def report(rows, methods):
    g = groups(rows)
    data = {
        name: {
            k: overview(sub, k)
            for k in (
                methods
                if name in ("total", "objetivo", "resto", "adyacentes", "control")
                else ("496", "502")
            )
        }
        for name, sub in g.items()
    }
    gates = criteria(data)
    result = dict(
        groups=data,
        criteria=gates,
        passed=all(gates.values()),
        scores=discriminate(rows),
        ranges={
            name: intervals(g[name], "502", "496")
            for name in ("total", "objetivo", "resto", "control")
        },
        targetCI=deltas(g["objetivo"], "502"),
    )
    (HERE / "Resultados502.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(gates)
    for group in ("total", "objetivo", "resto", "adyacentes", "control"):
        for k in ("496", "502"):
            print(
                group,
                k,
                *[
                    data[group][k][s]
                    for s in "anyPositive useful correctLong wrong fp new_fp mae".split()
                ],
            )
    return result
