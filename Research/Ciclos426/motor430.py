"""Una sola toma por decisión. Mantener 424 intacto como referencia."""

from metricas430 import READERS, REFS


def neural(z, inp):
    from datos402 import expand, observations
    from motor424 import neural as previous

    from ancla426 import predict as clock
    from inferir426 import predict

    x = expand(observations(z, inp), z)
    history = previous(z, inp)
    return (*history, predict(x), clock(x, history[-4]))


def policy(prior, m, prev, q, a, rival, loss, shared, new, fixed):
    from politica430 import decide

    from especialista429 import assess

    out = {k: prior[k] for k in REFS[:-1]}
    out["prev424"] = prior["final"]
    context = assess(out, m, prev, q, a, rival, loss, shared) if m["valid"] else None
    for name in READERS[len(REFS) :]:
        b = new.get(name, new["conjunto"])
        out[name], reason, audit = decide(
            out,
            m,
            prev,
            q,
            a,
            rival,
            loss,
            shared,
            b,
            float(fixed),
            context,
            expert=name != "sinExperto",
            anchor=name != "sinAncla",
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
    prev424,
    shared,
    new,
    fixed,
):
    from motor424 import evaluate as previous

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
        prev424,
        shared,
    )
    out, reason, audit = policy(
        prior,
        m,
        prev418["conjunto"],
        context,
        prev424["conjunto"],
        float(rival),
        float(loss),
        float(shared),
        new,
        fixed,
    )
    return out, reason, why, audit
