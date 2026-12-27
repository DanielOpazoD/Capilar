"""Comparación emparejada, con cobertura referida a todas las recuperaciones."""

import csv
import json
from collections import Counter

import numpy as np

from banco596 import HERE, WORK
from decision598 import combine, criterion, decide, evidence, raw

PAIRED = ("optico", "camara", "dificil", "replica")
OTHERS = ("externo", "swift", "historico", "anillo", "testigo")
ARMS = ("A", "B", "C", "D")


def load(name, rule):
    rows = json.loads((WORK / f"{name}.json").read_bytes())
    with np.load(WORK / f"{name}_fis.npz") as f:
        q = dict(f)
    p = np.load(WORK / f"{name}_redes.npy")
    out = {}
    if name == "historico":
        with np.load(WORK / "historico.npz") as f:
            out = {a: f[a] for a in ("c582", "c594", "c588b")}
    else:
        with np.load(WORK / f"{name}_previo.npz") as f:
            out = {a: f[a] for a in ("c582", "c594")}
        if name in PAIRED:
            t = np.load(WORK / f"{name}_588b.npy")
            out["c588b"] = np.where(t[:, 102] > 0, t[:, 103], np.nan)
    for k in ARMS:
        e = evidence(combine(p, k), q)
        out[k] = decide(e, rule)
        out[k + "0"] = raw(e)
    e = evidence(combine(p, rule["grupo"]), q)
    out["c600"] = decide(e, rule)
    out["estricto"] = decide(e, {**rule, "corte": 0.80})
    assert not np.isfinite(out["c600"][~q["valid"]]).any()
    assert len(rows) == len({r["id"] for r in rows}) == len(p)
    assert all(len(v) == len(rows) for v in out.values())
    return rows, out


def categories(rows):
    y = np.array([r["verdad"] or 0.0 for r in rows])
    k = np.array([r["caso"] for r in rows])
    pos = y > 0
    late = k == "pendiente"
    assert (pos == np.isin(k, ["llega", "neutra", "contaminada"])).all() and (
        y <= 8
    ).all()
    return y, k, pos, ~(pos | late), late


def stats(rows, d, b):
    y, k, pos, neg, late = categories(rows)
    a = np.isfinite(d)
    valid = np.isfinite(b)
    assert np.all((d[a] > 0) & (d[a] <= 8))
    h = pos & (abs(d - y) < 0.5)
    old = pos & (abs(b - y) < 0.5)
    common = pos & a & valid

    def n(m):
        return int(np.count_nonzero(m))

    def mae(t, m):
        return float(abs(t[m] - y[m]).mean()) if m.any() else None

    def pct(m):
        return {
            "n": n(m),
            "cifras": n(m & a),
            "aciertos": n(m & h),
            "mae": mae(d, m & a),
        }

    def u(w):
        return 100 * (
            (2 * n(h) - n(a & pos)) / n(pos)
            - w * (n(a & neg) / n(neg) + n(a & late) / n(late))
        )

    return {
        "llegadas": pct(pos),
        "rapidas": pct(pos & (y < 3)),
        "medias": pct((y >= 3) & (y < 6)),
        "lentas": pct(y >= 6),
        "limite": pct(y >= 7.5),
        "controles": n(neg),
        "pendientes": n(late),
        "fp": n(neg & a),
        "nuevos": n(neg & a & ~valid),
        "evitados": n(neg & ~a & valid),
        "anticipa": n(late & a),
        "anticipaNueva": n(late & a & ~valid),
        "anticipaEvitada": n(late & ~a & valid),
        "gana": n(h & ~old),
        "pierde": n(~h & old),
        "comun": n(common),
        "maeComun": mae(d, common),
        "maeBaseComun": mae(b, common),
        "clases": dict(Counter(k[neg & a].tolist())),
        "nuevas": dict(Counter(k[neg & a & ~valid].tolist())),
        "bruto": 2 * n(h) - n(a & pos) - 2 * n(a & ~pos),
        "u1": u(1),
        "u2": u(2),
        "u4": u(4),
    }


def contrasts(rows, all_d):
    y, _, pos, neg, late = categories(rows)
    _, groups = np.unique(
        [str(r.get("banco", "")) + "." + str(r["grupo"]) for r in rows],
        return_inverse=True,
    )
    count = int(groups.max() + 1)

    def collapse(v):
        return np.bincount(groups, weights=v, minlength=count)

    n = np.stack([collapse(m) for m in (pos, pos, neg, late, pos)], 1)

    def scores(d):
        hit = (abs(d - y) < 0.5) & pos
        a = np.isfinite(d)
        return np.stack(
            [
                collapse(v)
                for v in (hit, a & pos, a & neg, a & late, 2 * hit - (a & pos))
            ],
            1,
        )

    methods = {k: scores(d) for k, d in all_d.items()}
    delta = {
        f"600-{k}": methods["c600"] - methods[k]
        for k in ("c594", "c588b", "c582")
        if k in methods
    }
    for i, j in ("BA", "DC", "CA", "DB"):
        delta[i + "-" + j] = methods[i] - methods[j]
    delta["profesor"] = (delta["B-A"] + delta["D-C"]) / 2
    delta["espacio"] = (delta["C-A"] + delta["D-B"]) / 2
    delta["interaccion"] = delta["D-C"] - delta["B-A"]
    matrix = np.stack(list(delta.values()), 1)
    rng = np.random.default_rng(599)

    def scale(a, b):
        v = 100 * a / b
        v[..., 4] -= 2 * (v[..., 2] + v[..., 3])
        return v

    point = scale(matrix.sum(0), n.sum(0))
    flat = matrix.reshape(count, -1)
    rep = []
    for _ in range(30):
        sample = rng.integers(0, count, size=(100, count))
        freq = (
            np.bincount(
                (sample + np.arange(100)[:, None] * count).ravel(),
                minlength=100 * count,
            )
            .reshape(100, count)
            .astype(float)
        )
        rep.append(
            scale((freq @ flat).reshape(100, len(delta), 5), (freq @ n)[:, None, :])
        )
    lo, hi = np.percentile(np.concatenate(rep), [2.5, 97.5], axis=0)
    tab = np.stack([point, lo, hi], 2)
    return {
        key: {
            label: v.tolist()
            for label, v in zip(
                ("aciertosPP", "coberturaPP", "fpPP", "anticipaPP", "u2"),
                row,
                strict=True,
            )
        }
        for key, row in zip(delta, tab, strict=True)
    }


def record(name, rows, out, summary, brief):
    r = {k: stats(rows, d, out["c594"]) for k, d in out.items()}
    if "c588b" in out:
        r["frenteProfesor"] = stats(rows, out["c600"], out["c588b"])
    summary[name] = {"modelos": r, "efectos": contrasts(rows, out)}
    for k, v in r.items():
        if k == "frenteProfesor":
            continue
        l = v["llegadas"]
        s = v["lentas"]
        f = v["limite"]
        brief.append(
            [
                name,
                k,
                l["n"],
                l["cifras"],
                l["aciertos"],
                l["mae"],
                s["n"],
                s["aciertos"],
                f["n"],
                f["aciertos"],
                v["controles"],
                v["fp"],
                v["nuevos"],
                v["pendientes"],
                v["anticipa"],
                v["anticipaNueva"],
                v["u1"],
                v["u2"],
                v["u4"],
                v["bruto"],
            ]
        )
        if k in ("c588b", "c594", "c600") or name == "pareados":
            print(
                name,
                k,
                l["aciertos"],
                l["cifras"],
                round(l["mae"] or 0, 3),
                v["fp"],
                v["anticipa"],
                round(v["u2"], 1),
                v["bruto"],
                flush=True,
            )


def evaluate():
    rule = criterion()
    results = {"criterio": rule, "bancos": {}}
    report = results["bancos"]
    brief = [
        [
            "banco",
            "modelo",
            "llegadas",
            "cifras",
            "aciertos",
            "mae",
            "lentas",
            "aciertosLentos",
            "limite",
            "aciertosLimite",
            "controles",
            "fp",
            "nuevosVs594",
            "pendientes",
            "anticipa",
            "anticipaNuevaVs594",
            "u1",
            "u2",
            "u4",
            "bruto",
        ]
    ]
    keys = ("c582", "c588b", "c594", *ARMS, "c600", "estricto")
    table = [["banco", "id", "familia", "caso", "T90", *keys]]
    paired = []
    for name in (*PAIRED, *OTHERS):
        rows, out = load(name, rule)
        record(name, rows, out, report, brief)
        if name in PAIRED:
            paired.append((rows, out))
        for i, r in enumerate(rows):
            table.append(
                [name, r["id"], r["grupo"], r["caso"], r["verdad"]]
                + [
                    round(float(out[k][i]), 7)
                    if k in out and np.isfinite(out[k][i])
                    else ""
                    for k in keys
                ]
            )
        if name == "historico":
            for b in sorted({r["banco"] for r in rows}):
                sel = np.array([r["banco"] == b for r in rows])
                record(
                    "h_" + b,
                    [r for r in rows if r["banco"] == b],
                    {k: d[sel] for k, d in out.items()},
                    report,
                    brief,
                )
    record(
        "pareados",
        [r for rr, _ in paired for r in rr],
        {k: np.concatenate([o[k] for _, o in paired]) for k in paired[0][1]},
        report,
        brief,
    )
    (HERE / "Resultados600.json").write_text(
        json.dumps(results, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    for path, lines in [("Resumen600.csv", brief), ("Predicciones600.csv", table)]:
        with (HERE / path).open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(lines)


if __name__ == "__main__":
    evaluate()
