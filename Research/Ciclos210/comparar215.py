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
    rng = np.random.default_rng(202203)
    draws = np.zeros((30000, 2, 5))
    for label in ["173", "deriva", "estres"]:
        by = {}
        for r in rows:
            if r["bank"] != label:
                continue
            z = by.setdefault(r["seed"], np.zeros((2, 5)))
            for i, v in enumerate([k, "214"]):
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


KEYS = ["178", "190", "196", "202", "208", "214"]


def report(rows, key):
    z = summary(rows, key)
    z["hands"] = len({r["seed"] for r in rows})
    z["measuredHands"] = len(
        {r["seed"] for r in rows if np.isfinite(compare(r, key)[0])}
    )
    return z


def table(rows):
    return {k: report(rows, k) for k in KEYS}


def scores(rows, idx):
    obs = [r for r in rows if "forecast" in r]
    y = np.array([r["T"] if r["T"] is not None else np.inf for r in obs])
    probs = np.array([r["forecast"] for r in obs])
    q = probs.mean(1) if idx == 4 else probs[:, idx % 4]
    assert (q[:, 39] <= q[:, 40] + 2e-6).all() and (
        q[:, 40] <= 1 - q[:, 38] + 2e-6
    ).all()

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
        ece=ece(crossing, event),
        brierConfidence=float(np.mean((q[:, 39] - hit) ** 2)),
        brierCrossForHit=float(np.mean((crossing - hit) ** 2)),
        conditionalMAE=float(abs(residual[event]).mean()),
        hits=int((abs(residual) < 0.5).sum()),
        control90=int((~event & (crossing > 0.90)).sum()),
        active90=int((event & (crossing > 0.90)).sum()),
        bands=[part(v, v + 0.25) for v in np.arange(6, 8, 0.25)],
        wide=[part(v, v + 1) for v in range(4, 9)],
    )


def interventions(rows):
    names = ["base", "zonas", "expertos", "ambos", "promedio"]
    stats = {k: scores(rows, i) for i, k in enumerate(names)}
    for metric in ("conditionalMAE", "brier"):
        a, b, c, d = [stats[k][metric] for k in names[:4]]
        stats[metric] = dict(
            zones=((b - a) + (d - c)) / 2,
            experts=((c - a) + (d - b)) / 2,
            interaction=d + a - b - c,
        )
    return stats


def ece(p, y):
    binid = np.minimum(9, np.floor(10 * np.clip(p, 0, 1)).astype(int))
    return float(sum(abs((p - y)[binid == j].sum()) for j in range(10)) / len(p))


def auc(p, y):
    a = p[y][:, None] - p[~y]
    return float(((a > 0) + 0.5 * (a == 0)).mean())


def matched(rows, ref, new="214"):
    common = [r for r in rows if r[ref] and r[new]]
    return dict(
        prior=report(common, ref),
        now=report(common, new),
        gained=report([r for r in rows if not r[ref] and r[new]], new),
        lost=report([r for r in rows if r[ref] and not r[new]], ref),
    )


def strata(rows):
    slow = [r for r in rows if r["bank"] == "estres"]
    groups = dict(
        total=rows,
        principal=[r for r in rows if r["bank"] == "173"],
        deriva=[r for r in rows if r["bank"] == "deriva"],
        estres=slow,
        base=[r for r in slow if r["contrast"] == 1],
        alto=[r for r in slow if r["contrast"] > 1],
    )
    for j, (a, b) in enumerate([(0, 3), (3, 6), (6, 8), (8, 11)]):
        groups["t" + str(j)] = [
            r for r in rows if r["T"] is not None and a <= r["T"] < b
        ]
    return groups


def compression(panels):
    stats = {}
    for name, group in panels.items():
        same = {}
        for r in group:
            if r["sha"] in same:
                prev = same[r["sha"]]
                for k in KEYS:
                    assert bool(prev[k]) == bool(r[k])
                    if r[k]:
                        assert abs(prev[k]["t90"] - r[k]["t90"]) < 0.001
            same[r["sha"]] = r
        stats[name] = dict(
            distinct=len(same), lost=sum("forecast" not in r for r in group)
        )
    for left, right in [
        ("fina", "fuerte"),
        ("frontera", "fina"),
        ("frontera", "fuerte"),
    ]:
        both = []
        for a, b in zip(panels[left], panels[right], strict=True):
            assert a["key"] == b["key"] and a["rgbSHA"] == b["rgbSHA"] and a["rgbSHA"]
            assert a["T"] == b["T"]
            if a["sha"] == b["sha"]:
                assert bool(a["214"]) == bool(b["214"])
                if b["214"]:
                    assert abs(b["214"]["t90"] - a["214"]["t90"]) < 0.001
            if a["T"] is not None:
                both.append((a, b))
        change = {}
        for k in ["202", "208", "214"]:
            delta = [abs(a[k]["t90"] - b[k]["t90"]) for a, b in both if a[k] and b[k]]
            change[k] = dict(
                common=len(delta),
                onlyLeft=sum(bool(a[k]) and not b[k] for a, b in both),
                onlyRight=sum(bool(b[k]) and not a[k] for a, b in both),
                mean=float(np.mean(delta)) if delta else None,
                max=max(delta, default=None),
                beyond=sum(v >= 0.5 for v in delta),
            )
        stats[left + "_" + right] = change
    return stats


def prefix_check(rows):
    scenes = read(ROOT / "frontera/Escenas.json")
    bykey = {r["key"]: r for r in rows}
    tested = 0
    different = []
    for h in scenes:
        a = bykey[h["clips"][0]["key"]]
        for j in [1, 2, 3]:
            b = bykey[h["clips"][j]["key"]]
            first = h["copies"]["frontera"]["first"]["0" + str(j)]
            if not a["profile"] or not b["profile"]:
                continue
            stop = float("inf") if first is None else first / 30
            cutoff = min(a["start211"], b["start211"]) + 0.625 + 0.25 * np.arange(38)
            i = cutoff < stop
            if not i.any():
                continue
            tested += 1
            if abs(a["start211"] - b["start211"]) > 1e-6 or not np.allclose(
                np.array(a["curve211"])[i],
                np.array(b["curve211"])[i],
                atol=1e-5,
                rtol=0,
            ):
                different.append([a["key"], b["key"]])
    return dict(tested=tested, different=different)


def timing(rows):
    def one(group):
        out = dict(profiles=sum(r["profile"] for r in group))
        for k in ["variable", "fixed"]:
            metrics = report(group, k)
            ok = [r for r in group if np.isfinite(compare(r, k)[0])]

            def avg(v):
                return float(np.mean(v)) if v else None

            out[k] = dict(
                **metrics,
                meanClose=avg([r[k]["at"] - r[k]["onset"] for r in ok]),
                lag=avg([r[k]["at"] - r["start"] - r["T"] for r in ok]),
            )
        common = [
            r
            for r in group
            if np.isfinite(compare(r, "variable")[0])
            and np.isfinite(compare(r, "fixed")[0])
        ]
        out["paired"] = dict(
            n=len(common),
            meanSaved=avg([r["fixed"]["at"] - r["variable"]["at"] for r in common]),
        )
        return out

    return dict(main=one(rows[:640]), boundary=one(rows[640:]), total=one(rows))


def clocks(rows):
    measured = [r for r in rows if np.isfinite(compare(r, "214")[0])]
    if not measured:
        return None
    t = np.array([r["T"] for r in measured])
    dates = np.array([r["dates"] for r in measured])
    w = np.array([r["weights"] for r in measured])
    assert (w >= 0).all() and np.allclose(w.sum(1), 1)

    def score(v):
        delta = v - t
        return dict(
            hit=int((abs(delta) < 0.5).sum()),
            mae=float(abs(delta).mean()),
            bias=float(delta.mean()),
        )

    return dict(
        n=len(t),
        weights=w.mean(0).tolist(),
        single=[score(v) for v in dates.T],
        uniform=score(dates.mean(1)),
        chosen=score(np.array([r["214"]["t90"] for r in measured])),
    )


def evaluate(rows, panels, reg, p203, p209, online):
    assert list(map(len, [rows, reg, p203, p209, online])) == [
        1920,
        192,
        1920,
        1920,
        896,
    ]
    assert sum(r["T"] is not None for r in rows) == 864
    cases = rows + reg + p203 + p209 + panels["frontera"]
    assert (
        len({r["key"] for r in cases}) == 6208
        and len({r["seed"] for r in cases}) == 832
    )
    for p in panels.values():
        assert len(p) == 256 and sum(r["T"] is not None for r in p) == 64
        for j in range(0, 256, 4):
            a, b, c, d = p[j : j + 4]
            assert a["seed"] == b["seed"] == c["seed"] == d["seed"] and a["T"]
            assert np.allclose([r["limit"] for r in [b, c, d]], [0.85, 0.885, 0.898])
    assert {r["key"] for r in online[640:]} == {r["key"] for r in panels["frontera"]}
    assert {r["key"] for r in online[:640]} <= {r["key"] for r in rows}
    assert len({r["seed"] for r in online[:640]}) == 80
    sections = strata(rows)
    sections.update(panels, regresion=reg, h203=p203, h209=p209)
    sets = {k: table(v) for k, v in sections.items()}
    q = sets["total"]
    new = q["214"]
    ref = q["202"]
    criteria = dict(
        zero=not any(
            sets[k]["214"]["fp"]
            for k in [
                "total",
                "frontera",
                "fina",
                "fuerte",
                "regresion",
                "h203",
                "h209",
            ]
        ),
        coverage=new["valid"] > max(ref["valid"], q["208"]["valid"]),
        hit=new["hit"] > max(ref["hit"], q["208"]["hit"]),
        precision=new["precision"] >= max(ref["precision"], q["208"]["precision"]),
        mae=new["mae"] <= min(ref["mae"], q["208"]["mae"]),
        large=new["large"] <= min(ref["large"], q["208"]["large"]),
        fast=sets["t0"]["214"]["hit"] >= sets["t0"]["202"]["hit"],
        slow=sets["t2"]["214"]["hit"] >= sets["t2"]["208"]["hit"],
    )
    return dict(
        sets=sets,
        criteria=criteria,
        promote=all(criteria.values()),
        goal=new["coverage"] >= 0.3,
        matched={k: matched(rows, k) for k in ["190", "196", "202", "208"]},
        groups={
            k: interventions(sections[k])
            for k in [
                "total",
                "estres",
                "base",
                "alto",
                "frontera",
                "fina",
                "fuerte",
                "t0",
                "t2",
            ]
        },
        clocks={
            k: clocks(sections[k]) for k in ["total", "t0", "t1", "t2", "t3", "estres"]
        },
        bayes={k: resample(rows, k) for k in ["202", "208"]},
        timing=timing(online),
        prefix=prefix_check(online[640:]),
        compression=compression(panels),
    )


if __name__ == "__main__":
    r = evaluate(
        *(
            read(ROOT / (k + ".json"))
            for k in [
                "Lecturas",
                "Compresion",
                "Regresion",
                "Historico203",
                "Historico209",
                "Secuencial",
            ]
        )
    )
    assert read(ROOT / "Resultado.json") == r
    print("6.720 lecturas y 896 relecturas por cierres. Cumple protocolo", r["promote"])
