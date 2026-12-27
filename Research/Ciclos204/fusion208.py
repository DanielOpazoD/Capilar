"""Dos preguntas separadas. ¿Hubo cruce? ¿Con qué precisión podemos fecharlo?"""

import numpy as np
from rutas204 import ROOT, read
from fusion202 import inputs as earlier, predict as previous, clock, risk
from incertidumbre204 import optics
from reloj178 import summary
from evidencia182 import logit


def inputs(a, z, err, old, net, hz, new, spatial):
    d = earlier(a, z, err, old, net, hz)
    take, date, s = previous(d, read(ROOT.parent / "Ciclos198/Politica.json"))
    avg = new.mean(1)
    mu, width, med, peak, mass = summary(avg[:, :39])
    opt = optics(new)
    delta = med - date
    extra = np.column_stack(
        [
            logit(1 - avg[:, 38]),
            width,
            mass,
            mu - med,
            delta,
            abs(delta),
            avg[:, 39:42],
            new[:, :, 38:42].std(1),
            opt,
            spatial,
        ]
    )
    # Conservar la información continua incluso si la vía anterior se abstuvo.
    prior_guard = d["guard"]
    eligible = (
        (abs(med - a["when"]) < 0.95)
        & (mass > 0.39)
        & (d["spread"] < 0.72)
        & (prior_guard < 0.23)
        & (avg[:, 38] < 0.18)
    )
    return dict(
        accepted=take,
        previous=date,
        anchor=date + np.where(take, 0.18, 0.45) * delta.clip(-0.75, 0.75),
        eligible=d["eligible"] | eligible,
        raw=np.column_stack([d["raw"], extra]),
        risk=np.column_stack([d["risk"], s, extra]),
        quality=d["quality"],
        guard=avg[:, 38],
        near=avg[:, 41],
        trust=avg[:, 39],
        width=width,
        priorScore=s,
    )


def candidate(d, s, r):
    # Ninguna vía está exenta del examen de existencia del cruce.
    plausible = (d["guard"] < r["guard"]) & (d["near"] < r["near"])
    rescue = (
        d["eligible"]
        & (s[:, 1] > r["hit"])
        & (s[:, 2] > r["safe"])
        & (d["trust"] > 0.22)
    )
    return plausible & ((d["accepted"] & (s[:, 2] > r.get("veto", -1e6))) | rescue)


def approve(d, s, r):
    return candidate(d, s, r) & (s[:, 0] > r["cross"])


def predict(d, policy):
    s = risk(d, policy["risk"])
    return approve(d, s, policy["rule"]), clock(d, policy["clock"]), s
