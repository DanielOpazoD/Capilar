"""Métricas por mano. Reproducibles a partir de Lecturas.json sin leer perfiles."""

import numpy as np
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text())


def compare(r, k):
    e = r[k]
    valid = (
        e is not None and r["T"] is not None and e["at"] + 1e-7 >= r["start"] + r["T"]
    )
    fp = e is not None and not valid
    if e is not None:
        assert 0 < e["t90"] <= 10 and e["at"] >= e["onset"] >= 0
    return abs(e["t90"] - r["T"]) if valid else np.nan, fp


def summary(rows, key):
    errors, fp = zip(*(compare(r, key) for r in rows)) if rows else ([], [])
    e = np.array(errors)
    v = np.isfinite(e)
    pos = sum(r["T"] is not None for r in rows)
    false = [r["key"] for r, b in zip(rows, fp) if b]
    return dict(
        total=len(rows),
        positive=pos,
        controls=len(rows) - pos,
        valid=int(v.sum()),
        precision=float((e[v] < 0.5).mean()) if v.any() else None,
        hit=int((e < 0.5).sum()),
        coverage=float(v.sum() / pos) if pos else None,
        mae=float(e[v].mean()) if v.any() else None,
        large=int((e >= 1).sum()),
        early=sum(
            int(e[i] >= 0.5 and r[key]["t90"] < r["T"]) for i, r in enumerate(rows)
        ),
        fp=len(false),
        false=false,
    )


def resample(rows, k):
    rng = np.random.default_rng(190191)
    draws = np.zeros((30000, 2, 5))
    for label in ["173", "deriva", "estres"]:
        by = {}
        for r in rows:
            if r["bank"] != label:
                continue
            z = by.setdefault(r["seed"], np.zeros((2, 5)))
            for i, v in enumerate([k, "190"]):
                err, fp = compare(r, v)
                z[i] += [
                    r["T"] is not None,
                    np.isfinite(err),
                    err < 0.5,
                    err if np.isfinite(err) else 0,
                    err >= 1,
                ]
        h = np.stack(list(by.values()))
        w = rng.dirichlet(np.ones(len(h)), len(draws)) * len(h)
        draws += (w @ h.reshape(len(h), -1)).reshape(draws.shape)
    n, v, h, err, l = np.moveaxis(draws, -1, 0)
    diffs = {}
    for key, m in dict(
        coverage=v / n, hit=h / n, precision=h / v, mae=err / v, large=l / n
    ).items():
        d = m[:, 1] - m[:, 0]
        diffs[key] = dict(
            mean=float(d.mean()),
            interval=np.quantile(d, [0.025, 0.975]).tolist(),
            better=float((d < 0 if key in ("mae", "large") else d > 0).mean()),
        )
    diffs["joint"] = float(
        np.mean(
            (v[:, 1] > v[:, 0])
            & ((h / v)[:, 1] > (h / v)[:, 0])
            & ((err / v)[:, 1] <= (err / v)[:, 0])
            & (l[:, 1] <= l[:, 0])
        )
    )
    return diffs


KEYS = ["178", "182", "184", "190"]


def report(rows, key):
    z = summary(rows, key)
    z["hands"] = len({r["seed"] for r in rows})
    z["measuredHands"] = len(
        {r["seed"] for r in rows if np.isfinite(compare(r, key)[0])}
    )
    return z


def table(rows):
    return {k: report(rows, k) for k in KEYS}


def examine(rows, other):
    assert len(rows) == len({r["key"] for r in rows}) == 1920
    assert (
        len({r["seed"] for r in rows}) == 240
        and sum(r["T"] is not None for r in rows) == 864
    )
    assert len(other) == 192 and len({r["seed"] for r in other}) == 48
    assert not {r["seed"] for r in other} & {r["seed"] for r in rows}
    assert all(not (r["182"] and not r["190"]) for r in rows + other)
    slow = [r for r in rows if r["bank"] == "estres"]
    sets = {
        "total": rows,
        "principal": [r for r in rows if r["bank"] == "173"],
        "deriva": [r for r in rows if r["bank"] == "deriva"],
        "estres": slow,
        "base": [r for r in slow if r["contrast"] == 1],
        "alto": [r for r in slow if r["contrast"] > 1],
        "sinPiloto": [r for r in rows if r["seed"] not in (9500001, 9500002, 9500003)],
    }
    assert (
        len(slow) == 768 and len(sets["base"]) == 384 and len(sets["sinPiloto"]) == 1896
    )
    for j, (l, h) in enumerate([(0, 3), (3, 6), (6, 8), (8, 10.1)]):
        sets["tiempo" + str(j)] = [
            r for r in rows if r["T"] is not None and l <= r["T"] < h
        ]
    m = {k: table(v) for k, v in sets.items()}
    trial = {
        name: table([r for r in other if (r["contrast"] > 1) == high])
        for high, name in enumerate(["base", "alto"])
    }
    a, b, c = m["total"]["178"], m["total"]["182"], m["total"]["190"]
    e = m["estres"]
    criteria = dict(
        noFalse=c["fp"] == 0,
        more=c["valid"] > a["valid"],
        hits=c["hit"] > a["hit"],
        precision=c["precision"] > a["precision"],
        mae=c["mae"] <= a["mae"],
        large=c["large"] <= a["large"],
        slowHits=e["190"]["hit"] >= e["178"]["hit"],
        slowLarge=e["190"]["large"] <= e["178"]["large"],
        vs182=c["valid"] >= b["valid"]
        and c["hit"] >= b["hit"]
        and c["precision"] >= b["precision"]
        and c["large"] <= b["large"],
        regression=not report(other, "190")["fp"],
    )
    return dict(
        sets=m,
        trial=trial,
        criteria=criteria,
        promote=all(criteria.values()),
        goal=c["coverage"] >= 0.30,
        routes={
            key: report([r for r in rows if r["route190"] == key], "190")
            for key in ("178", "óptica", "adicional")
        },
        shared=table([r for r in rows if r["178"]]),
        bayes={k: resample(rows, k) for k in ["178", "182"]},
    )


def scores(rows, k):
    obs = [r for r in rows if k in r.get("predictions", {})]
    y = np.array([r["T"] if r["T"] is not None else np.inf for r in obs])
    prob = np.array([r["predictions"][k] for r in obs])
    assert np.isfinite(prob).all() and np.allclose(prob.sum(1), 1, atol=1e-5)
    q = 1 - prob[:, -1]
    cdf = prob[:, :38].cumsum(1)
    axis = 0.5 + np.arange(38) * 0.25
    event = np.isfinite(y)
    # La misma interpolación de la mediana condicional que en reloj178.
    w = np.maximum(prob[:, :38], 1e-10)
    w /= w.sum(1, keepdims=True)
    s = w.cumsum(1)
    j = (s < 0.5).sum(1)
    i = np.arange(len(j))
    med = axis[j] + 0.25 * (0.5 - s[i, j]) / w[i, j]
    err = abs(med[event] - y[event])
    pairs = {}
    for r, v in zip(obs, q):
        if r["bank"] == "estres":
            pairs.setdefault((r["seed"], r["slot"] // 2), {})[r["T"] is not None] = v
    dif = [a[True] - a[False] for a in pairs.values() if len(a) == 2]
    return dict(
        n=len(y),
        positive=int(event.sum()),
        brier=float(np.mean((q - event) ** 2)),
        rps=float(((cdf - (y[:, None] <= axis)) ** 2).mean()),
        above=int((q[event] > 0.9).sum()),
        control90=int((q[~event] > 0.9).sum()),
        conditionalMAE=float(err.mean()),
        hits=int((err < 0.5).sum()),
        pairs=len(dif),
        ordered=sum(int(v > 0) for v in dif),
    )


def ablate(rows):
    regular = ["uniforme", "pareada", "pronostico", "angular", "conjunto"]
    slow = [r for r in rows if r["bank"] == "estres"]
    groups = {
        "total": rows,
        "estres": slow,
        "base": [r for r in slow if r["contrast"] == 1],
        "alto": [r for r in slow if r["contrast"] > 1],
        "sinPiloto": [r for r in slow if r["seed"] not in (9500001, 9500002, 9500003)],
    }
    results = {}
    for k, g in groups.items():
        keys = regular if k == "total" else regular + ["doble"]
        results[k] = {key: scores(g, key) for key in keys}
        if k != "total":
            assert results[k]["doble"]["n"] == results[k]["pronostico"]["n"]
    for k, g in groups.items():
        err = [
            r["errorForecast"]
            for r in g
            if r["bank"] in ("deriva", "estres")
            and r["T"] is None
            and "errorForecast" in r
        ]
        values = np.array(err)
        results[k]["control"] = dict(
            n=len(err),
            learned=float(values[:, 0].mean()),
            flat=float(values[:, 1].mean()),
            wins=int((values[:, 0] < values[:, 1]).sum()),
        )
    return results


if __name__ == "__main__":
    rows = read(ROOT / "Lecturas.json")
    other = read(ROOT / "Regresion.json")
    m = examine(rows, other)
    assert m == read(ROOT / "Resultado.json")
    assert ablate(rows) == read(ROOT / "Brazos.json")
    print("Criterios cumplidos", m["promote"], "meta de cobertura", m["goal"])
