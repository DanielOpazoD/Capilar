"""Dos decisiones independientes. El reloj temprano nunca consulta la vía retrospectiva."""

from functools import lru_cache
import json
import numpy as np
from rasgos83 import END, curves, seq, features
from banco83 import HERE, HOME
from selector82 import sigmoid
from modelo77 import predict as tree
from experto80 import fit


@lru_cache
def policy():
    return json.loads((HERE / "Politica.json").read_text())


@lru_cache
def weights():
    with np.load(HERE / "selector.npz") as f:
        return dict(f)


def early(out, r):
    a, t = seq(out)
    ok = a[:, :, r["sequential"]] > r["threshold"]
    k = ok.argmax(1)
    return tuple(
        np.where(ok.any(1), z, -1.0) for z in (t[np.arange(len(k)), k], END[k])
    )


def signals(x, v, out, w):
    f, c = features(x, v, out)
    lin = ((f - w["mu"]) / w["sd"]).clip(-4, 4) @ w["b"] + w["inter"][0]
    cls, close, reg, bias, slow = [tree(f, w[f"t{i}"], w[f"v{i}"]) for i in range(5)]
    learned = reg + 0.6 * sigmoid((reg - 5.9) / 0.5) * (slow - reg)
    corrected = c[:, 1] + bias
    clocks = np.column_stack([corrected, learned, v[:, 1], v[:, 2], v[:, 3], c[:, 2]])
    med = np.median(clocks, axis=1)
    spread = np.median(abs(clocks - med[:, None]), axis=1)
    recent, phase, date, stop, d, u = curves(out)
    passed = phase.mean(1)[:, -3:].mean(1)
    veto = stop.mean(1)[:, -3:].mean(1)
    peak = c[:, 0]
    confidence = (0.5 * cls + 0.5 * lin).clip(-8, 8)
    prior = (0.5 * v[:, 12] + 0.5 * v[:, 13]).clip(-8, 8)
    deficit = (
        (0.10 - d[:, :, -3:].mean((1, 2))) / (0.04 + u[:, :, -3:].mean((1, 2)))
    ).clip(-2, 2)
    support = passed - veto + peak - 0.6 * c[:, 3] - 1.5 * spread
    alignment = abs(v[:, 2] - corrected)
    evidence = np.column_stack(
        [
            confidence + 0.50 * close + 1.5 * support,
            0.65 * confidence + 0.35 * prior + 0.55 * close + support + 0.45 * deficit,
            0.6 * confidence
            + 0.3 * prior
            + 0.65 * close
            + 1.6 * support
            + 0.3 * deficit
            - 0.5 * alignment,
            0.55 * confidence
            + 0.45 * prior
            + 0.5 * close
            + 0.35 * v[:, 7].clip(-4, 4)
            + support,
            0.7 * cls + 0.3 * lin + 1.4 * support + 0.65 * close + 0.35 * deficit,
            0.5 * confidence
            + 0.5 * prior
            + 0.35 * close
            + support
            + v[:, 9]
            - 0.6 * v[:, 8],
        ]
    )
    times = np.column_stack(
        [
            med,
            learned,
            0.5 * (corrected + learned),
            0.5 * (learned + v[:, 2]),
            0.5 * (med + corrected),
            0.6 * v[:, 2] + 0.4 * med,
            corrected,
        ]
    )
    ok = (
        (med >= 1)
        & (med <= 9.55)
        & (spread < 0.48)
        & (veto < 0.4)
        & (passed > 0.4)
        & (peak > 0.25)
        & (c[:, 3] < 1.0)
        & (d[:, :, :3].mean((1, 2)) > 0.17)
    )
    weak = (veto > 0.45) | (passed < 0.30) | (v[:, 7] < -1.0) | (peak < 0.19)
    return evidence, times, ok, weak


def decide(base, onset, q, r):
    if q is None:
        return base, "sin perfil"
    score, times, ok, weak = q
    t = float(times[r["clock"]])
    if base:
        if r["veto"] and weak:
            return None, "hipótesis rival"
        if (
            r["blend"]
            and abs(onset - base["onset"]) < 0.11
            and abs(t - base["t90"]) < 1.0
            and 1 <= t <= 9.55
        ):
            change = float(np.clip((t - base["t90"]) * r["blend"], -0.25, 0.25))
            return dict(
                base, t90=base["t90"] + change, at=max(base["at"], onset + 9.90)
            ), "reestimada"
        return base, "conservada"
    if not ok or not 1 <= t <= 9.55:
        return None, "desacuerdo o señal insuficiente"
    if score[r["route"]] <= r["cut"]:
        return None, "margen insuficiente"
    return dict(t90=t, onset=onset, at=onset + 9.90), "adicional"


def summary(t, h):
    res = []
    for mask in [t > 0, t >= 6]:
        k = mask & (h > 0)
        e = abs(t[k] - h[k])
        res.append(
            dict(
                valid=int(k.sum()),
                hits=int((e < 0.50).sum()),
                mae=float(e.mean()) if len(e) else None,
                rate=float((e < 0.50).mean()) if len(e) else None,
            )
        )
    return res


def choose():
    rows = json.loads((HOME / "dev.json").read_text())
    with np.load(HOME / "dev.npz") as f:
        x, v = f["x"], f["v"]
    out = np.load(HOME / "salida.npy")
    seeds = np.array([r["seed"] for r in rows])
    train = seeds < 3680000
    assert train.sum() == 3276 and (~train).sum() == 1308
    true = np.array([r["T"] or -1 for r in rows])
    lag = np.array([r["start"] - r["onset"] for r in rows])
    target = np.where(true > 0, true + lag, -1)
    f, c = features(x[train], v[train], out[train])
    w = fit(f, c, target[train])
    np.savez_compressed(HERE / "selector.npz", **w)
    # La unidad de riesgo es el primer anuncio entre todas las oportunidades.
    s, tt = seq(out)
    danger = (true[:, None] < 0) | (END < target[:, None])
    thresholds = s[danger].max(0) + 0.035
    paths = []
    for i, cut in enumerate(thresholds):
        r = dict(sequential=i, threshold=float(cut))
        u, a = early(out, r)
        assert not ((u > 0) & ((true < 0) | (a < target))).any()
        paths.append(dict(**r, stats=summary(true[~train], u[~train])))
    first = max(paths, key=lambda r: sum(a["hits"] for a in r["stats"]))
    q = signals(x[~train], v[~train], out[~train], w)
    rcal = [r for r, k in zip(rows, train) if not k]
    t = true[~train]
    base = np.array([(r["base"] or {}).get("t90", -1.0) for r in rcal])
    b = summary(t, base)
    cuts = q[0][(t < 0) & q[2]].max(0) + 0.60
    results = []
    for route, cut in enumerate(cuts):
        for clock in range(q[1].shape[1]):
            for blend in (0, 0.25, 0.5):
                for veto in [True, False]:
                    p = dict(
                        route=route, cut=float(cut), clock=clock, blend=blend, veto=veto
                    )
                    h = q[1][:, clock].copy()
                    good = (h >= 1) & (h <= 9.55)
                    ok = (q[0][:, route] > cut) & q[2] & good
                    change = np.clip((h - base) * blend, -0.25, 0.25)
                    sync = np.array(
                        [
                            abs(a["onset"] - (a["base"] or {}).get("onset", -1)) < 0.11
                            for a in rcal
                        ]
                    )
                    known = np.where(
                        good & sync & (abs(h - base) < 1.0), base + change, base
                    )
                    h = np.where(
                        base > 0, np.where(q[3] & veto, -1, known), np.where(ok, h, -1)
                    )
                    assert not ((h > 0) & (t < 0) & (base < 0)).any()
                    stats = summary(t, h)
                    fp = int(((t < 0) & (h > 0)).sum())
                    passes = all(
                        y["valid"] > a["valid"]
                        and y["hits"] > a["hits"]
                        and y["mae"] <= a["mae"]
                        and y["rate"] >= a["rate"]
                        for a, y in zip(b, stats)
                    )
                    score = (
                        sum(
                            2 * y["hits"] - 0.65 * y["valid"] - 30 * y["mae"]
                            for y in stats
                        )
                        - 6 * fp
                    )
                    results.append(
                        dict(**p, stats=stats, fp=fp, score=score, passes=passes)
                    )
    results.sort(key=lambda z: (z["passes"], z["score"]), reverse=True)
    data = dict(
        before=b,
        fpBefore=int(((t < 0) & (base > 0)).sum()),
        early=paths,
        alternatives=len(results),
        passed=sum(x["passes"] for x in results),
        best=results[0],
    )
    print(json.dumps(data, indent=1))
    (HOME / "candidatos.json").write_text(json.dumps(results))
    (HERE / "Desarrollo.json").write_text(json.dumps(data, indent=1))
    p = {k: results[0][k] for k in ("route", "cut", "clock", "blend", "veto")}
    p.update(sequential=first["sequential"], threshold=first["threshold"])
    (HERE / "Politica.json").write_text(json.dumps(p, indent=1))


if __name__ == "__main__":
    choose()
