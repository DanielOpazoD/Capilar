"""Lectura de un video. La evaluación por pareja se hace después de almacenar la decisión."""

from metricas436 import READERS, REFS


def neural(z, inp):
    from datos402 import expand, observations
    from motor430 import neural as previous

    import espacio433
    import inferir432
    import reloj435

    history = previous(z, inp)
    x = expand(observations(z, inp), z)
    prev = history[-2]
    scores = inferir432.predict(x, prev)
    optical = espacio433.predict(x)
    time = reloj435.predict(x, prev)
    return (*history, list(zip(scores, optical, time, strict=True)))


def policy(prior, m, b, gpu, space, clock, shared, loss):
    from politica436 import decide

    out = {k: prior[k] for k in REFS[:-1]}
    out["prev430"] = prior["final"]
    for name in READERS[len(REFS) :]:
        out[name], reason = decide(
            out,
            m,
            b,
            gpu.get(name, gpu["conjunto"]),
            space,
            clock,
            shared,
            loss,
            area=name != "sinArea",
            specialist=name != "sinReloj",
        )
    return out, reason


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
    extra,
):
    from motor430 import evaluate as previous

    prior, why, _, audit = previous(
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
    )
    gpu, space, clock = extra
    out, reason = policy(
        prior, m, new["conjunto"], gpu, space, clock, float(shared), float(loss)
    )
    audit.update(
        median430=new["conjunto"]["median"],
        event430=new["conjunto"]["event"],
        area433=space["area"],
        peak433=space["peak"],
        cross433=space["cross"],
        lost434=space["lost"],
        time435=clock["time"],
        late435=clock["late"],
        before435=clock["before"],
    )
    for k, arm in gpu.items():
        for j, v in arm.items():
            audit[j + "432" if k == "conjunto" else k + "_" + j + "432"] = v
    return out, reason, why, audit
