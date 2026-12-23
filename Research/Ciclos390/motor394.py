"""Ruta de un solo video. No recibe el identificador ni las etiquetas."""

import numpy as np
from datos378 import features
from inferir379 import predict as prior
from inferir387 import predict as earlier
from politica387 import evaluate as previous

from inferir393 import predict
from politica394 import decide
from referencia392 import extract
from trayectorias394 import reconstruct

ARMS = ("normal", "doble", "pares", "ambos", "conjunto")


def alternatives(raw):
    for arm in ARMS:
        fits = reconstruct([p[arm]["d"] for p in raw], [p[arm]["density"] for p in raw])
        for p, fit in zip(raw, fits, strict=True):
            p[arm]["trajectory"] = fit
    return raw


def neural(z, inp):
    x = features(z, inp)
    pred = predict(np.concatenate((x, extract(z)), axis=2).astype("f"))
    return prior(x), earlier(x), alternatives(pred)


def policy(old, m, p, e, f, a):
    out = {k: old[k] for k in ("base", "principal", "revisada", "anterior", "previa")}
    out["ultima"] = old["final"]
    for arm in ARMS:
        key = "final" if arm == "conjunto" else arm
        out[key], why = decide(out["anterior"], out["ultima"], m, p, e, f, a[arm])
    out["sinFisica"], _ = decide(
        out["anterior"], out["ultima"], m, p, e, f, a["conjunto"], physics=False
    )
    return out, why


def evaluate(old, m, p, e, f, b, u, a):
    last, _, reason = previous(old, m, p, e, f, b, u)
    out, why = policy(last, m, p, e, f, a)
    return out, why, reason
