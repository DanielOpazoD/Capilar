"""Métricas por mano. Reproducibles a partir de Lecturas.json sin leer perfiles."""

import numpy as np
from datos174 import ROOT, read, write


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
    errors, fp = zip(*(compare(r, key) for r in rows))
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
    rng = np.random.default_rng(178179)
    draws = np.zeros((30000, 2, 5))
    for label in ["173", "deriva", "estres"]:
        by = {}
        for r in rows:
            if r["bank"] != label:
                continue
            z = by.setdefault(r["seed"], np.zeros((2, 5)))
            for i, v in enumerate([k, "178"]):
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


def analyze(rows):
    assert len(rows) == 1920 and len({r["key"] for r in rows}) == 1920
    assert (
        len({r["seed"] for r in rows}) == 240
        and sum(r["T"] is None for r in rows) == 1056
    )
    banks = {
        "total": rows,
        **{s: [r for r in rows if r["bank"] == s] for s in ["173", "deriva", "estres"]},
    }
    keys = ["136", "154", "166", "172", "178"]
    tab = {s: {k: summary(rr, k) for k in keys} for s, rr in banks.items()}
    checks = {"controls": tab["total"]["178"]["fp"] == 0}
    comparison = {}
    for k in ["166", "172"]:
        t = tab["total"]
        e = tab["estres"]
        for f in ["precision", "coverage"]:
            checks[k + f] = t["178"][f] > t[k][f]
        for f in ["mae", "large"]:
            checks[k + f] = t["178"][f] <= t[k][f]
        checks[k + "slow"] = (
            e["178"]["hit"] >= e[k]["hit"] and e["178"]["large"] <= e[k]["large"]
        )
        checks[k + "fp"] = not (set(t["178"]["false"]) - set(t[k]["false"]))
        gained = [r for r in rows if r["178"] and not r[k]]
        lost = [r for r in rows if not r["178"] and r[k]]
        common = [r for r in rows if r["178"] and r[k]]
        comparison[k] = dict(
            gained=summary(gained, "178"),
            lost=summary(lost, k),
            common={v: summary(common, v) for v in [k, "178"]},
            bayes=resample(rows, k),
        )
    selected = [r for r in rows if r["178"] and r["T"] is not None]
    intervals = [r["range90"] for r in selected]
    ci = dict(
        n=len(selected),
        inside=sum(int(lo <= r["T"] <= hi) for r, (lo, hi) in zip(selected, intervals)),
        width=float(np.mean([h - l for l, h in intervals])) if intervals else None,
    )
    reasons = {
        s: sum(r["T"] is not None and r["reason"] == s for r in rows)
        for s in sorted({r["reason"] for r in rows})
    }
    return dict(
        banks=tab,
        checks=checks,
        passAll=all(checks.values()),
        paired=comparison,
        intervals=ci,
        reasons=reasons,
    )


if __name__ == "__main__":
    z = analyze(read(ROOT / "Lecturas.json"))
    assert z == read(ROOT / "Resultado.json")
    print("Métricas verificadas. Supera los criterios", z["passAll"])
