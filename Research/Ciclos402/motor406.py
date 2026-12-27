"""Solo utiliza datos del video actual. El simulador queda fuera de esta ruta."""

from metricas406 import READERS, REFS
from politica406 import decide


def neural(z, inp):
    from motor400 import neural as previous

    from datos402 import expand, observations
    from inferir402 import predict
    from informacion405 import context

    x = expand(observations(z, inp), z)
    return (*previous(z, inp), predict(x), context(x))


def policy(w, m, f, new, context):
    old = w["out"]
    out = {k: old[k] for k in REFS}
    for key in READERS[len(REFS) :]:
        arm = new.get(key, new["conjunto"])
        out[key], why, audit = decide(
            old,
            m,
            f,
            w["latest"],
            arm,
            context,
            info=key != "sinInfo",
            vote=key != "sinVoto",
            focus=key not in ("normal", "restaurado", "sinFoco"),
        )
    return out, why, audit


def evaluate(old, m, p, e, f, b, u, a, prev, sup, new, context):
    from motor400 import evaluate as previous

    from previos402 import pack

    prior, why, _, _ = previous(old, m, p, e, f, b, u, a, prev, sup)
    w = pack(prior, a["conjunto"], prev["conjunto"])
    out, reason, audit = policy(w, m, f, new, context)
    return out, reason, why, audit
