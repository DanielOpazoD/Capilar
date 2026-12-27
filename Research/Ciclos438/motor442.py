"""Una toma por decisión. Ninguna función de inferencia recibe etiquetas de una pareja."""

from metricas442 import READERS, REFS


def signals(z, inp, prev, old, experts):
    from datos402 import expand, observations

    import inferir438
    import observador441

    x = expand(observations(z, inp), z)
    scores = inferir438.predict(x, prev, old, [e[2] for e in experts])
    return list(zip(scores, observador441.predict(x), strict=True))


def decide(old, primary, m, b, experts, shared, loss, signals):
    from politica436r import decide as revision
    from politica442 import reader

    from datos438 import clocks

    prior, spatial, h = experts
    g = prior["conjunto"]
    baseline = revision(old, m, b, g, spatial, h, shared, loss)[0]
    nets, obs = signals
    first, alt = clocks(b, old, h)
    out = {"prev436": primary, "prev436r": baseline}
    for k in READERS[len(REFS) :]:
        out[k], reason = reader(
            baseline,
            m,
            b,
            g,
            spatial,
            h,
            shared,
            loss,
            nets.get(k, nets["conjunto"]),
            obs,
            first,
            alt,
            observer=k != "sinObservador",
            adjust=k != "sinAjuste",
        )
    audit = {"candidateTime": alt, "referenceTime": first, "quality442": m["quality"]}
    for k, v in nets.items():
        for field, score in v.items():
            audit[("" if k == "conjunto" else k + "_") + field + "438"] = score
    for k, v in obs.items():
        audit[k + "441"] = v
    return out, reason, audit
