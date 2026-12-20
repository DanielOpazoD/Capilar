"""Desarrollar solo con manos conocidas y fijar una política antes de abrir la prueba."""

import json
from functools import lru_cache

import numpy as np

from banco81 import HERE, HOME


@lru_cache
def policy():
    return json.loads((HERE / "Politica.json").read_text())


def clocks(v):
    med, _, _, _, _, _, _, _, _, _, _, reg, corrected, neural, prev, _, fit, sd = v.T
    # The physical date only contributes when the curve appears well constrained.
    rival = np.where((sd < 0.6) & (abs(fit - med) < 0.80), fit, med)
    return np.column_stack(
        [
            med,
            corrected,
            0.5 * (med + neural),
            0.5 * (corrected + reg),
            0.5 * (rival + med),
            0.5 * (corrected + prev),
        ]
    )


def risk(v):
    (
        t,
        gate,
        linear,
        close,
        p,
        peak,
        width,
        spread,
        delta,
        noise,
        margin,
        reg,
        corr,
        mean,
        old,
        prior,
        fit,
        sd,
    ) = v.T
    support = np.tanh(delta * 20)
    photo = np.tanh(margin / 3)
    # Scores are ordinal. Multiple comparisons within a movie are not independent.
    ev = 0.5 * gate + 0.5 * linear + 0.6 * close + 2 * peak - 1.3 * width - 1.5 * spread
    return np.column_stack(
        [
            ev + support + photo,
            ev + 0.4 * prior + support,
            ev + 1.5 * photo + 2 * support - 1.5 * spread,
            ev + 0.3 * prior + 1.5 * photo + support - 2 * width,
            ev + 1.5 * close + support + photo - 2.5 * spread,
            0.4 * prior + support + photo + 2 * p - 3 * spread + gate,
        ]
    )


def eligible(v):
    t, gate, lin, close, p, peak, w, spread, delta, noise, margin, *_ = v.T
    return (
        (p > 0.45)
        & (peak > 0.27)
        & (spread < 0.65)
        & (t >= 1.0)
        & (t < 9.55)
        & (noise < 1.5)
        & (delta > 0)
    )


def decide(old, start, v, rule):
    if v is None:
        return old, "sin perfil"
    a = v[None]
    t = clocks(a)[0, rule["clock"]]
    if old is not None:
        if (
            v[4] > 0.50
            and v[7] < 0.5
            and abs(t - old["t90"]) <= 0.65
            and abs(start - old["onset"]) <= 0.1
            and v[8] > 0
            and rule["blend"] > 0
        ):
            w = rule["blend"]
            return dict(
                t90=float((1 - w) * old["t90"] + w * t),
                at=float(start + 9.9),
                onset=float(start),
            ), "fecha revisada"
        return old, "conservada"
    if v[8] <= 0:
        return None, "detención compite"
    if not eligible(a)[0] or not 1 <= t <= 9.55:
        return None, "señal o relojes discordantes"
    if risk(a)[0, rule["route"]] <= rule["cut"]:
        return None, "margen insuficiente"
    return dict(t90=float(t), at=float(start + 9.9), onset=float(start)), "nueva"


def candidates():
    with np.load(HOME / "inspeccion.npz") as d:
        v, t, cal = [d[k] for k in ("v", "t", "cal")]
    r = json.loads((HOME / "etiquetas.json").read_text())
    y = np.array([a["T"] or 0 for a in r])
    old = np.array([(a["base"] or {}).get("t90", 0) for a in r])
    q = eligible(v)
    neg = (t <= 0) | (t > 9.9)
    # The additional optical controls from 80 are a stress check on known hands.
    reject = neg & q
    if not reject.any():
        raise ValueError("Sin controles elegibles")
    rules = []
    for j, s in enumerate(risk(v).T):
        limit = float(s[reject].max() + 0.50)
        mask = cal & q & (s > limit) & (old == 0)
        assert not np.any(mask & neg)
        for i, b in enumerate(clocks(v).T):
            ix = mask & (b >= 1.0) & (b <= 9.55)
            changed = (
                cal
                & (old > 0)
                & ~neg
                & (abs(old - b) <= 0.65)
                & (v[:, 4] > 0.5)
                & (v[:, 7] < 0.5)
                & (v[:, 8] > 0)
            )
            for w in (0.0, 0.35, 0.65):
                pred = np.where(ix, b, np.where(changed, w * b + (1 - w) * old, old))
                ok = cal & ~neg & (pred > 0)
                err = abs(pred - y)
                add = ix & ok
                good = add & (err < 0.5)
                # Reward additional correct estimates. Penalize inaccurate additions.
                gain = np.where(err < 0.5, 1.0, -3.0) + np.clip(0.35 - err, -1.0, 0.35)
                objective = float(gain[ok].sum() + 0.5 * gain[ok & (y >= 6)].sum())
                rules.append(
                    dict(
                        route=j,
                        clock=i,
                        blend=w,
                        cut=limit,
                        margin=0.50,
                        objective=objective,
                        controls=int(reject.sum()),
                        add=int(add.sum()),
                        hits=int(good.sum()),
                        slow=int((add & (y >= 6)).sum()),
                        slowHits=int((good & (y >= 6)).sum()),
                        mae=float(np.mean(err[ok])) if ok.any() else None,
                    )
                )
    return sorted(rules, key=lambda d: (d["slowHits"] == 0, -d["objective"]))


if __name__ == "__main__":
    rules = candidates()
    (HOME / "opciones.json").write_text(json.dumps(rules, indent=1))
    (HERE / "Politica.json").write_text(json.dumps(rules[0], indent=1))
    print(rules[0])
