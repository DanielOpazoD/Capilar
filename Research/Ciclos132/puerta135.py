"""Admisión separada del reloj, a partir de evidencia de cruce e imagen."""

import numpy as np
from motores133 import context, apply, inputs, mix
from arbol133 import predict


def evidence(data, confidence, tree):
    signals = data["signals"]
    votes = signals[:, 7:11].mean(1)
    active = data.get("terminal", data["vote"])
    if "newSignals" in data:
        votes = 0.5 * (votes + data["newSignals"][:, :4].mean(1))
    # Logits de presencia, opinión no lineal y dos detectores lineales.
    return np.column_stack([votes, confidence, tree]), active


def gate(data, scores, active, rule):
    q = np.array(rule["weights"])
    value = scores @ q + rule["strength"] * data["margin"].clip(-3, 0)
    cur = data["cur"]
    both = data["a"] & data["b"]
    keep = cur & (data["vote"] > 0.54) & (active > np.where(both, 0.4, 0.76))
    possible = (
        (~cur)
        & (~data["clipped"])
        & (data["quality"] > -1.5)
        & (data["vote"] > 0.84)
        & (active > 0.78)
    )
    return keep, possible, value


def decide(data, scores, active, policy):
    rule = policy["gate"]
    keep, possible, value = gate(data, scores, active, rule)
    opened = possible & (value > rule["cut"])
    return keep | opened, opened, value - rule["cut"]


def calculate(data, policy):
    features = context(data)
    votes = np.mean(
        [
            np.column_stack([apply(features, p) for p in model["gate"]])
            for model in policy["models"]
        ],
        0,
    )
    tree = (
        np.mean([predict(features, m) for m in policy["trees"]], 0)
        if policy["trees"]
        else np.zeros(len(votes))
    )
    scores, active = evidence(data, votes, tree)
    accept, opened, margin = decide(data, scores, active, policy)
    d, x = inputs(data)
    risk = np.mean([apply(x, m["time"]) for m in policy["models"]], 0)
    if policy.get("method") == "joint":
        logits = np.mean([apply(x, m) for m in policy["joint"]], 0)
        risk[:, : d.shape[1]] = -logits
    when, weights = mix(d, risk, **policy["clock"])
    return dict(
        accept=accept, opened=opened, margin=margin, when=when, weights=weights, dates=d
    )


def message(event, tracked=True):
    if not tracked and not event:
        return "Indeterminado · seguimiento insuficiente"
    if event is None:
        return "T90 sin confirmar en la ventana de 10 s"
    time = event["t90"]
    if not 0 < time <= 10:
        return "Fuera del intervalo de medición"
    return (
        "T90 entre 8 y 10 s"
        if time >= 8
        else ("T90 de %.2f s" % time).replace(".", ",")
    )


def emit(start, result):
    if not np.isfinite(result["when"]).all():
        raise ValueError("Fecha inválida")
    return [
        dict(onset=float(a), at=float(a) + 9.9, t90=float(t)) if take else None
        for a, t, take in zip(start, result["when"], result["accept"], strict=True)
    ]
