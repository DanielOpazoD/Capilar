"""Confirmar la existencia del cruce sin decidir su fecha con el reloj."""

import numpy as np
from motores133 import calibrate, apply
from desarrollo139 import summary
from reconstruir168 import evidence
from evidencia165 import design


def features(d, r164, u):
    old, recent, lag, penalty, peak = design(d, r164)
    older = np.column_stack(
        [
            old,
            d["score"],
            d["terminal"],
            d["unc"],
            recent,
            lag,
            penalty,
            peak,
            d["margin"].clip(-4, 4),
        ]
    )
    # Fechas concretas y clases de referencia quedan fuera de esta decisión.
    trace = u["descriptors"]
    support = np.minimum(recent, lag) - 32 * penalty
    return np.column_stack([older, trace]), support


def scores(d, u, x, model):
    strength = apply(x[0], model)
    tail = u["domain"].clip(-5, 5)
    v = np.log((u["p"].clip(0.001) / np.maximum(0.001, 1 - u["p"]))).min(1)
    diff = (d["terminal"] - u["terminal"].mean(1)).clip(-0.10, 0.10)
    return dict(
        combination=strength,
        independent=strength + 0.48 * tail + 0.25 * v,
        stability=strength + 0.65 * x[1] - 0.4 * np.abs(diff * 50),
        conservative=strength + 0.5 * tail + 0.6 * x[1] - 0.3 * np.maximum(-v, 0),
    )


def groups(d, u):
    # La rama exploratoria siempre necesita persistencia y un testigo externo
    # o evidencia fuerte del perfil de densidad óptica.
    strong = (u["p"].min(1) > 0.70) & (u["domain"] > 0) & (u["terminal"].max(1) < 0.098)
    return dict(
        confirmed=d["persistent"] & d["previous"],
        joint=d["persistent"] & (d["previous"] | strong),
        consensus=d["persistent"] & d["previous"] & strong,
    )


def screen(d, r164, r, policy, direct):
    u = evidence(r, direct, policy["domain"]["rgb" if direct else "mov"])
    g = policy["gate"]
    x = features(d, r164, u)
    margin = scores(d, u, x, g["model"])[g["name"]] - g["cut"]
    eligible = groups(d, u)[g["group"]]
    # Protección adicional frente a una falsa meseta. Dos fuentes discordantes
    # pueden vetar incluso a 154. Nunca se incorpora 160 o 166 en bloque.
    veto = ((u["p"].max(1) < 0.35) & (u["domain"] < 0)) | (
        (u["terminal"].min(1) > 0.105) & (u["p"].mean(1) < 0.5)
    )
    gate = (d["strict"] | (eligible & (margin > 0))) & ~veto
    assert not np.any(gate & ~d["persistent"])
    return gate, dict(veto=veto, eligible=eligible, margin=margin, **u)


def fit_gate(d, r164, r, domain):
    u = evidence(r, False, domain["mov"])
    x = features(d, r164, u)
    y = d["ok"]
    groups_all = groups(d, u)

    def fit(tr):
        model = calibrate(x[0], y, tr & d["persistent"])
        result = {}
        for name, q in scores(d, u, x, model).items():
            for group, eligible in groups_all.items():
                neg = eligible & tr & ~y
                # Si no hay controles en el subgrupo usar todos los del 136.
                if neg.sum() < 3:
                    neg = groups_all["confirmed"] & tr & ~y
                assert neg.any()
                cut = float(q[neg].max() + 0.16 * np.std(q[eligible & tr & y]))
                result[name, group] = (q - cut, cut)
        return model, result

    model, full = fit(np.ones(len(y), bool))
    held = {k: np.zeros(len(y)) for k in full}
    for j in np.unique(d["fold"]):
        keep = d["fold"] != j
        _, separate = fit(keep)
        for key, (a, _) in separate.items():
            held[key][~keep] = a[~keep]
    report = {}
    policies = {}
    for key, (a, cut) in full.items():
        name, group = key
        k = name + "/" + group
        # Añadir un colchón si un grupo de desarrollo no visto superó el umbral.
        outside = held[key]
        mask = groups_all[group]
        extra = max(0.0, float(np.max(outside[mask & ~y], initial=-1)) + 0.05)
        admit = d["strict"] | (mask & (a > extra))
        oof = d["strict"] | (mask & (outside > 0))
        safe = d["strict"] | (mask & (outside > extra))
        report[k] = dict(
            fit=summary(d, admit),
            held=summary(d, oof),
            adjusted=summary(d, safe),
            extra=extra,
        )
        policies[k] = dict(name=name, group=group, model=model, cut=float(cut + extra))

    def rank(k):
        data = report[k]

        def value(s):
            z = data[s]
            return z["all"]["valid"] + z["slow"]["valid"] + z["recentSlow"]["valid"]

        return (-data["held"]["all"]["fp"], min(value("fit"), value("adjusted")))

    choice = max(report, key=rank)
    return policies[choice], choice, report
