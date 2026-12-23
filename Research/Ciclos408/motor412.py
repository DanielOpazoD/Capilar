"""La ruta de evaluación y la de lectura individual comparten las decisiones."""

from metricas412 import READERS, REFS
from politica412 import decide


def neural(z, inp):
    from datos402 import expand, observations
    from motor406 import neural as previous

    from inferir408 import predict
    from rival411 import score

    x = expand(observations(z, inp), z)
    return (*previous(z, inp), predict(x), score(x))


def policy(prior, m, f, prev, q, new, rival):
    out = {k: prior[k] for k in REFS[:-1]}
    out["prev406"] = prior["final"]
    for k in READERS[len(REFS) :]:
        a = new[k] if k in new else new["conjunto"]
        out[k], reason, audit = decide(
            out,
            m,
            f,
            prev,
            q,
            a,
            float(rival),
            check=k != "sinRival",
            timing=k != "sinTiempo",
        )
    return out, reason, audit


def evaluate(old, m, p, e, f, b, u, a, prev, sup, prev406, context, new, rival):
    from motor406 import evaluate as previous

    prior, why, _, _ = previous(old, m, p, e, f, b, u, a, prev, sup, prev406, context)
    out, reason, audit = policy(prior, m, f, prev406["conjunto"], context, new, rival)
    return out, reason, why, audit
