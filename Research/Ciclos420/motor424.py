"""Conservar los lectores históricos separados de la evaluación del candidato."""

from metricas424 import READERS, REFS
from politica424 import decide


def neural(z, inp):
    from datos402 import expand, observations
    from motor418 import neural as previous

    from compartido423 import score
    from inferir420 import predict

    x = expand(observations(z, inp), z)
    return (*previous(z, inp), predict(x), score(x))


def policy(prior, m, prev, q, new, rival, loss, shared):
    out = {k: prior[k] for k in REFS[:-1]}
    out["prev418"] = prior["final"]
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
            float(shared),
            expert=k != "sinExperto",
            anchor=k != "sinAncla",
        )
    return out, reason, audit


def evaluate(
    old,
    m,
    p,
    e,
    f,
    b,
    u,
    a,
    prev,
    sup,
    prev406,
    context,
    prev412,
    rival,
    prev418,
    loss,
    new,
    shared,
):
    from motor418 import evaluate as previous

    prior, why, _, _ = previous(
        old,
        m,
        p,
        e,
        f,
        b,
        u,
        a,
        prev,
        sup,
        prev406,
        context,
        prev412,
        rival,
        prev418,
        loss,
    )
    out, reason, audit = policy(
        prior, m, prev418["conjunto"], context, new, rival, loss, shared
    )
    return out, reason, why, audit
