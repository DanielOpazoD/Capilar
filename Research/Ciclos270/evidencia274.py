"""Márgenes y dos explicaciones de una misma observación."""

from functools import lru_cache
import numpy as np
from rutas270 import ROOT, read, PRIOR, T
from observacion274 import predict as optical
from alternativas274 import contrast
from reloj274 import features, predict, calibrate
from regla268 import decide as old
from zonas266 import predict as colors
from cola266 import outputs
from reloj268 import adjust
from evidencia268 import settings, legacy
from perfil270 import infer


@lru_cache(None)
def models():
    return [
        dict(np.load(ROOT / (name + ".npz")))
        for name in ("Optica274", "Biblioteca274", "Reloj274")
    ]


def observations(a, raw):
    from evidencia268 import nets

    color, tail, clock, former = settings()
    obs = colors(raw, color)
    c = outputs(obs, tail)
    dt = adjust(a, obs, clock)
    z, check = nets(a["profile"])
    res, templates, weight = models()
    signal, opt = optical(a["profile"], obs, res)
    alt = contrast(signal, templates)
    net, mean, sigma, prob, risk = infer(a["profile"])
    return (
        z,
        check,
        c,
        dt,
        former,
        signal,
        opt,
        alt,
        net,
        mean,
        sigma,
        prob,
        risk,
        weight,
    )


def assemble(
    a,
    d,
    q,
    z,
    check,
    c,
    dt,
    former,
    signal,
    opt,
    alt,
    net,
    mean,
    sigma,
    prob,
    risk,
    weight,
    pairs=None,
):
    ok, when, _, priorScores = old(a, d, q, z, check, c, dt, former)
    x = features(a, d, q, z, dt, c, signal, opt, alt, net, mean, sigma, prob, risk)
    shift = predict(x, weight) if pairs is None else calibrate(a, x, pairs)
    return dict(
        a=a,
        d=d,
        q=q,
        z=z,
        dt=dt,
        priorScores=priorScores,
        ok268=ok,
        time268=when,
        opt=opt,
        alt=alt,
        net=net,
        mean=mean,
        sigma=sigma,
        prob=prob,
        risk=risk,
        shift=shift,
    ), x


def test(a, raw):
    a, when, d, q = legacy(a)
    inputs, _ = assemble(a, d, q, *observations(a, raw))
    return inputs, when


def development():
    from desarrollo274 import development as dev

    a, d, q, z, check, c, dt, pairs, *_ = dev()
    s = np.load(T / "dev274.npz")
    n = np.load(T / "dev270.npz")
    inputs, x = assemble(
        a,
        d,
        q,
        z,
        check,
        c,
        dt,
        read(PRIOR / "Regla268.json"),
        s["res"],
        s["opt"],
        np.load(T / "devalt.npy"),
        n["net"],
        n["mean"],
        n["sigma"],
        n["prob"],
        n["risk"],
        None,
        pairs,
    )
    return inputs, x, pairs
