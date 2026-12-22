"""Conservar todos los comparadores y calcular las nuevas señales a partir de una sola toma."""

from functools import lru_cache
import numpy as np
from rutas276 import ROOT, PRIOR, read
from campo277 import field
from optica278 import summary
from evidencia274 import observations, assemble
from evidencia268 import legacy
from regla274 import decide as previous
from perfil276 import infer
from reloj279 import evidence, predict
from hipotesis279 import contrast


@lru_cache(None)
def models():
    return [
        dict(np.load(ROOT / (name + ".npz")))
        for name in ("curvaRobusta278", "planaRobusta278", "Reloj279")
    ]


def test(a, raw):
    a, prior, d, q = legacy(a)
    obs = observations(a, raw)
    original = obs[5]
    m, _ = assemble(a, d, q, *obs)
    ok, date, _, _ = previous(**m, rule=read(PRIOR / "Regla274.json"))
    features = field(raw)
    curve, flat, clock = models()
    x, v = evidence(
        m,
        prior,
        summary(features, curve),
        summary(features, flat, False),
        original,
        *infer(a["profile"]),
    )
    v["hyp"] = contrast(v["combined"])
    return dict(m=m, v=v, shifts=predict(x, clock), ok274=ok), prior, ok, date
