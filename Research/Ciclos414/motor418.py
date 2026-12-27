"""Conservar los lectores históricos separados de la evaluación del candidato."""

from politica418 import decide

from metricas418 import READERS, REFS


def neural(z, inp):
    from datos402 import expand, observations
    from motor412 import neural as previous

    from inferir414 import predict
    from perdida417 import score

    x = expand(observations(z, inp), z)
    return (*previous(z, inp), predict(x), score(x))


def policy(prior, m, prev, q, new, rival, loss):
    out = {k: prior[k] for k in REFS[:-1]}
    out["prev412"] = prior["final"]
    for k in READERS[len(REFS) :]:
        a = new.get(k, new["conjunto"])
        out[k], reason, audit = decide(
            out,
            m,
            prev,
            q,
            a,
            float(rival),
            float(loss),
            optical=k != "sinPerdida",
            residual=k != "sinResiduo",
        )
    return out, reason, audit


def evaluate(
    old, m, p, e, f, b, u, a, prev, sup, prev406, context, prev412, rival, new, loss
):
    from motor412 import evaluate as previous

    prior, why, _, _ = previous(
        old, m, p, e, f, b, u, a, prev, sup, prev406, context, prev412, rival
    )
    out, reason, audit = policy(
        prior, m, prev412["conjunto"], context, new, rival, loss
    )
    return out, reason, why, audit
