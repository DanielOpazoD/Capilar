"""Extremos inclusivos, fallos pareados, intervalos agrupados por mano."""

from collections import Counter
import numpy as np
from metricas448 import mark
from metricas472 import groups
from metricas478 import stats
from datos483 import HERE
import json

PRIOR = ("448", "454", "460", "466", "466S", "472R", "478R")
ABLATIONS = dict(
    sinContacto="contact",
    sinRecentrar="move",
    sinOculto="optic",
    sinRed="network",
    sinAmpliar="expand",
    sinAjuste="correct",
)
METHODS = (*PRIOR, "484", "484S", *ABLATIONS)
KEYS = ("correctLong", "point", "hit", "useful", "wrong", "fp", "emitted")


def band(r):
    return 7.5 <= (r["T"] or 0) <= 8.5


def partition(rows):
    d = groups(rows)
    d["banda"] = [r for r in rows if band(r)]
    d["inferior"] = [r for r in d["banda"] if r["T"] < 8]
    d["superior"] = [r for r in d["banda"] if r["T"] >= 8]
    d["fuera"] = [r for r in rows if r["T"] and not band(r)]
    d["control"] = [r for r in rows if not r["T"]]
    for tag in sorted({r["tag"] for r in rows}):
        d[tag + "Banda"] = [r for r in d["banda"] if r["tag"] == tag]
    for c in [0, 18, 28]:
        d[f"crf{c}Banda"] = [r for r in d["banda"] if r["crf"] == c]
    for t in (7.5, 8, 8.5):
        d[f"exacto{t}"] = [r for r in rows if r["T"] == t]
    return {k: v for k, v in d.items() if v}


def bootstrap(rows, candidate):
    # Las mismas manos con todos sus controles y codificaciones, estratos separados.
    rng = np.random.default_rng(484)
    vals = 0
    for tag in sorted({r["tag"] for r in rows}):
        chunk = [r for r in rows if r["tag"] == tag]
        hands = []
        for seed in sorted({r["seed"] for r in chunk}):
            block = [r for r in chunk if r["seed"] == seed]
            counts = Counter()
            for r in block:
                a, b = (mark(r, r[k]) for k in (candidate, "478R"))
                for k in KEYS:
                    counts[k] += a[k] - b[k]
                if a["point"] and b["point"]:
                    counts["common"] += 1
                    counts["delta"] += a["error"] - b["error"]
            hands.append([counts[k] for k in (*KEYS, "common", "delta")])
        mat = np.asarray(hands)
        vals += mat[rng.integers(len(mat), size=(10000, len(mat)))].sum(1)
    result = dict(
        zip(
            KEYS,
            np.percentile(vals[:, : len(KEYS)], [2.5, 97.5], axis=0).T.tolist(),
            strict=True,
        )
    )
    common = vals[vals[:, -2] > 0]
    result["validCommon"] = len(common)
    result["maeCommon"] = (
        np.percentile(common[:, -1] / common[:, -2], [2.5, 97.5]).tolist()
        if len(common)
        else None
    )
    return result


def scores(rows):
    def score(x, y):
        x, y = np.asarray(x), np.asarray(y, dtype=bool)
        d = x[y, None] - x[~y][None, :]
        return dict(
            n=len(x),
            auc=float(((d > 0) + 0.5 * (d == 0)).mean()) if d.size else None,
            brier=float(((x - y) ** 2).mean()) if len(x) else None,
        )

    allr = [r for r in rows if r["valid"]]
    b = [r for r in allr if band(r)]
    result = {}
    for k in ("temporal", "dual", "duel", "warp", "ensemble", "fixed"):

        def get(r, side):
            x = r["fixed" if k == "fixed" else "boundary"]
            if k in ("fixed", "ensemble"):
                return x["late" if side else "event"]
            return x[k + ("Late" if side else "")]

        result[k] = dict(
            event=score([get(r, False) for r in allr], [r["T"] for r in allr]),
            late=score([get(r, True) for r in b], [r["T"] >= 8 for r in b]),
        )
    return result


def decision(d, tags):
    a = "484"
    gates = {}
    for ref in ("478R", "460"):
        sub = d["banda"]
        u, v = sub[a], sub[ref]
        x, y = d["total"][a], d["total"][ref]
        gates[ref] = dict(
            moreBand=u["useful"] > v["useful"],
            long=u["correctLong"] >= v["correctLong"],
            points=u["point"] >= v["point"],
            hits=u["hit"] >= v["hit"],
            error=u["mae"] is not None and (v["mae"] is None or u["mae"] <= v["mae"]),
            ppv=(x["ppv"] or 0) >= (y["ppv"] or 0),
            total=x["useful"] >= y["useful"],
        )
    gates["safety"] = {
        m: not (v["new_fp"] or v["new_wrong"]) for m, v in d["safety"][a].items()
    }
    gates["subsets"] = {
        tag: d[tag + "Banda"][a]["useful"] >= d[tag + "Banda"]["478R"]["useful"]
        for tag in tags
    }
    return gates, all(all(v.values()) for v in gates.values())


def report(rows):
    tags = sorted({r["tag"] for r in rows})
    sub = partition(rows)
    d = {k: {m: stats(v, m, "478R") for m in METHODS} for k, v in sub.items()}
    d["safety"] = {m: {k: stats(rows, m, k) for k in PRIOR} for m in ("484", "484S")}
    d["intervals"] = {key: bootstrap(sub[key], "484") for key in ("banda", "total")}
    d["networks"] = scores(rows)
    d["hands"] = len({r["seed"] for r in rows})
    d["distinct"] = len({r["sha"] for r in rows})
    d["bandReasons"] = dict(Counter(r["reason"] for r in sub["banda"]))
    d["gates"], d["pass"] = decision(d, tags)
    d["incidents"] = [
        dict(
            key=r["key"],
            seed=r["seed"],
            case=r["case"],
            T=r["T"],
            crf=r["crf"],
            kind=k,
            reason=r["reason"],
            inherited=bool(mark(r, r["478R"])[k]),
        )
        for r in rows
        for k in ("fp", "wrong")
        if mark(r, r["484"])[k]
    ]
    return d


def save(rows, title):
    d = report(rows)
    (HERE / f"{title}484.json").write_text(
        json.dumps(d, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    for k in ("total", "banda", "inferior", "superior"):
        print(
            title,
            k,
            [
                (
                    m,
                    *[
                        round(d[k][m].get(y) or 0, 3)
                        for y in (
                            "point",
                            "mae",
                            "hit",
                            "correctLong",
                            "claims",
                            "fp",
                            "wrong",
                            "useful",
                        )
                    ],
                )
                for m in ("460", "478R", "484", "484S")
            ],
        )
    print("Criterios", d["gates"])
    return d


if __name__ == "__main__":
    for src, dest in [("Evaluacion", "Resultados"), ("Extra", "Confirmacion")]:
        file = HERE / f"{src}484.jsonl"
        if file.exists():
            save(list(map(json.loads, file.read_text().splitlines())), dest)
