"""Cuánto explica el tiempo, el seguimiento y la imagen. Una fila por prefijo, sin descartar controles."""

import numpy as np
from datos174 import AXIS, labels
from decision177 import action, combine, quality_predict, audit_wait


def scores(p, y):
    truth = y[:, None] <= np.arange(38)
    c = np.cumsum(p[:, :, :38], -1)
    errors = c - truth[:, None, :]
    return dict(
        cruce=np.mean(errors.diagonal(axis1=1, axis2=2) ** 2, 0).tolist(),
        horizonte=np.mean(errors[:, :, -1] ** 2, 0).tolist(),
        orden=np.mean(errors**2, (0, 2)).tolist(),
        nll=(-np.log(np.maximum(1e-10, p[np.arange(len(p)), :, y]))).mean(0).tolist(),
    )


def reliability(p, y):
    # Probabilidad de que haya cruzado al final del horizonte.
    prob = 1 - p[:, -1, 38]
    bins = []
    for j in range(10):
        a = np.minimum((prob * 10).astype(int), 9) == j
        bins.append(
            dict(
                n=int(a.sum()),
                predicted=float(prob[a].mean()) if a.any() else None,
                actual=float((y[a] < 38).mean()) if a.any() else None,
            )
        )
    return bins


def benchmark(x, rr, d, policy):
    y, t = labels(rr)
    true_time = t + np.array([r["start"] - r["onset"] for r in rr])
    prior = np.asarray(policy["prior"])
    p = combine(d, policy["cal"])
    candidates = dict(
        reloj=np.broadcast_to(prior, p.shape),
        calidad=quality_predict(x, np.asarray(policy["quality"]), prior),
        red=d["n"],
        fisica=d["f"],
        mezcla=p,
    )
    results = {k: scores(a, y) for k, a in candidates.items()}
    for k, v in results.items():
        print(k, *(f"{m}={np.mean(z):.5f}" for m, z in v.items()))
    action_data = action(p)
    wait = audit_wait(action_data, t, true_time, policy["wait"])
    return dict(n=len(x), scores=results, reliability=reliability(p, y), waiting=wait)


def adversarial(x, policy, origin=21):
    """Continuar el perfil sin cambio o con una rampa óptica común, no videos independientes."""
    from inferencia174 import neural
    from fisica176 import infer

    cut = origin + 1
    frozen = x.copy()
    frozen[:, cut:] = frozen[:, origin:cut]
    drift = frozen.copy()
    for j in [178, 185, *range(192, 244, 4)]:
        drift[:, cut:, j : j + 3] += np.linspace(0, 1, 38 - cut)[
            None, :, None
        ] * np.array([0.10, 0.04, -0.04])
    allx = np.concatenate([x, frozen, drift], 0)
    d = dict(**neural(allx), f=infer(allx))
    pp = combine(d, policy["cal"])
    errors = {}
    for name, arr in [("red", d["n"]), ("filtrado", d["f"]), ("mezcla", pp)]:
        a, b, c = np.split(arr[:, :cut], 3)
        errors[name] = float(max(np.abs(a - b).max(), np.abs(a - c).max()))
        assert errors[name] < 1e-5
    before = 1 - pp[:, -1, -1]
    normal, fixed, lighting = np.split(before, 3)
    changes = action(pp)
    v, w, z = np.split(changes["action"][:, -1], 3)
    return dict(
        count=len(x),
        until=float(AXIS[origin] + 0.125),
        prefixErrors=errors,
        actualMean=float(normal.mean()),
        fixedMean=float(fixed.mean()),
        driftMean=float(lighting.mean()),
        fixedToDrift=float(abs(fixed - lighting).mean()),
        points=[int((r == 1).sum()) for r in (v, w, z)],
        lostIfFrozen=int(((v == 1) & (w != 1)).sum()),
        flipWithLight=int(((w == 1) != (z == 1)).sum()),
    )
