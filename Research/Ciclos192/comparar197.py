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
    rng = np.random.default_rng(196197)
    draws = np.zeros((30000, 2, 5))
    for label in ["173", "deriva", "estres"]:
        by = {}
        for r in rows:
            if r["bank"] != label:
                continue
            z = by.setdefault(r["seed"], np.zeros((2, 5)))
            for i, v in enumerate([k, "196"]):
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


KEYS = ["178", "182", "190", "sinCurvas", "sinConfianza", "196"]


def report(rows, key):
    z = summary(rows, key)
    z["hands"] = len({r["seed"] for r in rows})
    z["measuredHands"] = len(
        {r["seed"] for r in rows if np.isfinite(compare(r, key)[0])}
    )
    return z


def table(rows):
    return {k: report(rows, k) for k in KEYS}


def examine(rows, more, reg):
    assert (
        len(rows) == len({r["key"] for r in rows}) == 1920
        and sum(r["T"] is not None for r in rows) == 864
    )
    assert len(more) == len(reg) == 192 and sum(r["T"] is not None for r in more) == 96
    assert len(set(r["seed"] for r in rows + more + reg)) == 336
    assert len(set(r["key"] for r in rows + more + reg)) == 2304
    slow = [r for r in rows if r["bank"] == "estres"]
    assert len(slow) == 768
    groups = dict(
        total=rows,
        principal=[r for r in rows if r["bank"] == "173"],
        deriva=[r for r in rows if r["bank"] == "deriva"],
        estres=slow,
        base=[r for r in slow if r["contrast"] == 1],
        alto=[r for r in slow if r["contrast"] > 1],
        transferencia=more,
        hill=[r for r in more if r["group"] == 0],
        gamma=[r for r in more if r["group"] == 1],
        regresion=reg,
    )
    for i, (lo, hi) in enumerate([(0, 3), (3, 6), (6, 8), (8, 11)]):
        groups[f"t{i}"] = [r for r in rows if r["T"] is not None and lo <= r["T"] < hi]
    metrics = {k: table(rr) for k, rr in groups.items()}
    a, b, c, d = [metrics["total"][k] for k in ("178", "182", "190", "196")]
    e = metrics["estres"]
    criteria = dict(
        noFalse=d["fp"] == 0,
        transfer=not metrics["transferencia"]["196"]["fp"],
        regression=not metrics["regresion"]["196"]["fp"],
        coverage=d["valid"] > a["valid"] and d["valid"] >= max(b["valid"], c["valid"]),
        hits=d["hit"] > a["hit"] and d["hit"] >= max(b["hit"], c["hit"]),
        precision=d["precision"] > a["precision"]
        and d["precision"] >= max(b["precision"], c["precision"]),
        mae=d["mae"] <= a["mae"],
        large=d["large"] <= min(a["large"], b["large"], c["large"]),
        slowHits=e["196"]["hit"] >= max(e[k]["hit"] for k in ("178", "182")),
        slowLarge=e["196"]["large"] <= min(e[k]["large"] for k in ("178", "182")),
    )
    matched = {}
    for k in ["178", "182", "190"]:
        matched[k] = dict(
            common=table([r for r in rows if r[k] and r["196"]]),
            new=report([r for r in rows if not r[k] and r["196"]], "196"),
            lost=report([r for r in rows if r[k] and not r["196"]], k),
        )
    return dict(
        sets=metrics,
        criteria=criteria,
        promote=all(criteria.values()),
        goal=d["coverage"] >= 0.30,
        matched=matched,
        bayes={k: resample(rows, k) for k in ("178", "182", "190")},
    )


def scores(rows, idx):
    obs = [r for r in rows if "predictions" in r]
    y = np.array([r["T"] if r["T"] is not None else np.inf for r in obs])
    probs = np.array([r["predictions"] for r in obs])
    q = probs.mean(1) if idx == 4 else probs[:, idx]
    assert np.isfinite(q).all() and np.allclose(q[:, :39].sum(1), 1, atol=1e-5)
    event = np.isfinite(y)
    crossing = 1 - q[:, 38]
    w = q[:, :38].clip(1e-10)
    w /= w.sum(1, keepdims=True)
    axis = 0.5 + 0.25 * np.arange(38)
    c = w.cumsum(1)
    j = (c < 0.5).sum(1)
    i = np.arange(len(j))
    med = axis[j] + 0.25 * (0.5 - c[i, j]) / w[i, j]
    residual = med - y
    hit = abs(w @ (axis - 0.125) - y) < 0.5

    def part(lo, hi):
        mask = (y >= lo) & (y < hi)
        return dict(
            n=int(mask.sum()),
            bias=float(residual[mask].mean()) if mask.any() else None,
            mae=float(abs(residual[mask]).mean()) if mask.any() else None,
        )

    return dict(
        n=len(y),
        positive=int(event.sum()),
        brier=float(np.mean((crossing - event) ** 2)),
        brierConfidence=float(np.mean((q[:, 39] - hit) ** 2)),
        brierCrossForHit=float(np.mean((crossing - hit) ** 2)),
        conditionalMAE=float(abs(residual[event]).mean()),
        hits=int((abs(residual) < 0.5).sum()),
        control90=int((~event & (crossing > 0.90)).sum()),
        active90=int((event & (crossing > 0.90)).sum()),
        bands=[part(v, v + 0.25) for v in np.arange(6, 8, 0.25)],
        wide=[part(v, v + 1) for v in range(4, 9)],
    )


def experiments(rows, transfer):
    names = ["estrecho", "amplio", "estrechoCoste", "amplioCoste", "mezcla"]
    slow = [r for r in rows if r["bank"] == "estres"]
    groups = {
        "total": rows,
        "estres": slow,
        "base": [r for r in slow if r["contrast"] == 1],
        "alto": [r for r in slow if r["contrast"] > 1],
        "transferencia": transfer,
        "hill": [r for r in transfer if r["group"] == 0],
        "gamma": [r for r in transfer if r["group"] == 1],
    }
    out = {
        k: {name: scores(g, i) for i, name in enumerate(names)}
        for k, g in groups.items()
    }
    m = out["estres"]
    checks = {}
    for key in ("", "Coste"):
        q, r = m["estrecho" + key], m["amplio" + key]
        checks["amplio" + key] = dict(
            lower=None
            if not r["bands"][0]["n"]
            else abs(r["bands"][0]["bias"]) < abs(q["bands"][0]["bias"]),
            upper=None
            if not r["bands"][-1]["n"]
            else abs(r["bands"][-1]["bias"]) < abs(q["bands"][-1]["bias"]),
            mae=r["conditionalMAE"] <= q["conditionalMAE"],
        )
    return dict(groups=out, checks=checks)


if __name__ == "__main__":
    rows, other, reg = [
        read(ROOT / (k + ".json")) for k in ("Lecturas", "Transferencia", "Regresion")
    ]
    result = examine(rows, other, reg)
    assert result == read(ROOT / "Resultado.json")
    assert experiments(rows, other) == read(ROOT / "Brazos.json")
    print("Cumple criterios", result["promote"], "cobertura 30%", result["goal"])
