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
            for i, v in enumerate([k, "208"]):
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


KEYS = ["178", "182", "190", "196", "202", "208"]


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
    names = ["base", "zonas", "coste", "ambos", "promedio"]
    stats = {k: scores(rows, i) for i, k in enumerate(names)}
    for metric in ("conditionalMAE", "brier"):
        a, b, c, d = [stats[k][metric] for k in names[:4]]
        stats[metric] = dict(
            zones=((b - a) + (d - c)) / 2,
            cost=((c - a) + (d - b)) / 2,
            interaction=d + a - b - c,
        )
    return stats


def ece(p, y):
    binid = np.minimum(9, np.floor(10 * np.clip(p, 0, 1)).astype(int))
    return float(sum(abs((p - y)[binid == j].sum()) for j in range(10)) / len(p))


def auc(p, y):
    a = p[y][:, None] - p[~y]
    return float(((a > 0) + 0.5 * (a == 0)).mean())


def diagnostic(rows):
    available = [r for r in rows if "forecast" in r]
    q = np.array([r["forecast"] for r in available]).mean(1)
    y = np.array([r["T"] is not None for r in available])
    near = np.array([r["near"] for r in available])
    known = y | near
    scores = np.array([r["score208"] for r in available])
    score = 1 / (1 + np.exp(-scores[:, 0]))
    ok = np.array(
        [r["T"] is not None and abs(r["proposal208"] - r["T"]) < 0.5 for r in available]
    )
    order = np.argsort(-scores[:, 1], kind="stable")
    aurc = float((np.cumsum(~ok[order]) / np.arange(1, len(ok) + 1)).mean())
    valid = [r for r in available if r["tail"]]
    band = np.array([r["band"] for r in valid])
    true = np.array([r["tail"] for r in valid])
    delta = band[:, :, 1] - true
    good = (band[:, :, 0] <= true) & (band[:, :, 2] >= true)
    hands = {r["seed"] for r in valid}
    miss = {r["seed"] for r, hit in zip(valid, good.all(1)) if not hit}
    out = dict(
        profiles=len(y),
        near=int(near.sum()),
        events=int(y.sum()),
        nearAccepted=sum(bool(r["208"]) and r["near"] for r in available),
        brier=float(np.mean((score - y) ** 2)),
        ece=ece(score, y),
        auc=auc(score, y),
        aurc=aurc,
        nearVsEvent=auc(q[known, 41], near[known]),
        specialistAUC=auc(q[:, 41], near),
        specialistBrier=float(((q[:, 41] - near) ** 2).mean()),
        tail=dict(
            eligible=len(valid),
            hands=len(hands),
            coveredHands=len(hands) - len(miss),
            windows=float(good.mean()),
            films=float(good.all(1).mean()),
            mae=float(abs(delta).mean()),
            width=float((band[:, :, 2] - band[:, :, 0]).mean()),
        ),
    )
    return out


def evaluate(rows, extra, reg, prior):
    assert list(map(len, [rows, extra, reg, prior])) == [1920, 256, 192, 1920]
    cases = rows + extra + reg + prior
    assert (
        len({r["key"] for r in cases}) == 4288
        and len({r["seed"] for r in cases}) == 592
    )
    assert sum(r["T"] is not None for r in rows) == 864
    for i in range(0, len(extra), 4):
        block = extra[i : i + 4]
        assert len({r["seed"] for r in block}) == 1
        assert block[0]["T"] and all(r["T"] is None for r in block[1:])
        assert np.allclose([r["limit"] for r in block[1:]], [0.85, 0.885, 0.898])
    slow = [r for r in rows if r["bank"] == "estres"]
    groups = dict(
        total=rows,
        principal=[r for r in rows if r["bank"] == "173"],
        deriva=[r for r in rows if r["bank"] == "deriva"],
        estres=slow,
        base=[r for r in slow if r["contrast"] == 1],
        alto=[r for r in slow if r["contrast"] > 1],
        frontera=extra,
        p85=extra[1::4],
        p885=extra[2::4],
        p898=extra[3::4],
        regresion=reg,
        historico=prior,
    )
    for i, (a, b) in enumerate([(0, 3), (3, 6), (6, 8), (8, 11)]):
        groups["t" + str(i)] = [
            r for r in rows if r["T"] is not None and a <= r["T"] < b
        ]
    sets = {k: table(g) for k, g in groups.items()}
    q = sets["total"]
    candidate = q["208"]
    s = sets["estres"]
    baselines = [q[k] for k in ("178", "190", "196", "202")]
    criteria = dict(
        improveCoverage=candidate["valid"] > q["202"]["valid"],
        improvePrecision=candidate["precision"] > q["202"]["precision"],
        noFalse=not any(
            sets[k]["208"]["fp"]
            for k in ("total", "frontera", "regresion", "historico")
        ),
        mae=candidate["mae"] <= min(r["mae"] for r in baselines),
        large=candidate["large"] <= min(r["large"] for r in baselines),
        slowHits=s["208"]["hit"] >= max(s[k]["hit"] for k in ["178", "190", "202"]),
        slowLarge=s["208"]["large"]
        <= min(s[k]["large"] for k in ["178", "190", "202"]),
    )
    for key in ["valid", "hit", "precision"]:
        value = candidate[key]
        criteria[key] = value > q["178"][key] and value >= max(
            r[key] for r in baselines
        )
    matched = {}
    for k in ("178", "190", "196", "202"):
        common = [r for r in rows if r[k] and r["208"]]
        matched[k] = dict(
            prior=report(common, k),
            now=report(common, "208"),
            gained=report([r for r in rows if not r[k] and r["208"]], "208"),
            lost=report([r for r in rows if r[k] and not r["208"]], k),
        )
    valid = [r for r in rows if np.isfinite(compare(r, "208")[0])]
    errors = [r for r in valid if compare(r, "208")[0] >= 0.5]
    stats = dict(
        errors=len(errors),
        started=float(np.mean([abs(r["208"]["onset"] - r["start"]) for r in valid])),
        persisted=sum(
            abs(r["208"]["onset"] + r["208"]["t90"] - r["start"] - r["T"]) >= 0.5
            for r in errors
        ),
    )
    return dict(
        sets=sets,
        promote=all(criteria.values()),
        criteria=criteria,
        goal=candidate["coverage"] >= 0.30,
        matched=matched,
        errors=stats,
        bayes={k: resample(rows, k) for k in matched},
        groups={
            k: interventions(groups[k])
            for k in [
                "total",
                "estres",
                "base",
                "alto",
                "frontera",
            ]
        },
        diagnostic=diagnostic(rows),
    )


if __name__ == "__main__":
    data = [
        read(ROOT / (k + ".json"))
        for k in ("Lecturas", "Frontera", "Regresion", "Historico")
    ]
    r = evaluate(*data)
    assert r == read(ROOT / "Resultado.json")
    print("4.288 lecturas comprobadas. Cumple protocolo", r["promote"])
