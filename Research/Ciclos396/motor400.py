"""Decisión en un solo video. Los clasificadores no reciben metadatos del simulador."""

import numpy as np

from metricas400 import READERS, REFS
from politica400 import decide


def quality(x):
    y = x[:, 24:, 72:74].astype(float)
    return list(
        zip(
            y[:, :, 0].mean(1).tolist(),
            np.median(y[:, :, 1], axis=1).tolist(),
            strict=True,
        )
    )


def neural(z, inp):
    from datos378 import features
    from motor394 import neural as previous
    from referencia392 import extract

    import calidad397
    import local399
    from inferir396 import predict

    x = np.concatenate(
        (features(z, inp), extract(z), calidad397.extract(z), local399.extract(z)),
        axis=2,
    ).astype("f")
    return (*previous(z, inp), predict(x), quality(x))


def policy(old, m, p, e, f, prior, new, sup):
    out = {k: old[k] for k in REFS[:-1]}
    out["referencia"] = old["final"]
    for key in READERS[len(REFS) :]:
        arm = new.get(key, new["conjunto"])
        out[key], why, audit = decide(
            out,
            m,
            p,
            e,
            f,
            prior,
            arm,
            sup,
            quality=key != "sinCalidad",
            side=key != "sinLado",
            expert=key != "sinExperto" and key not in ("local", "normal"),
        )
    return out, why, audit


def evaluate(old, m, p, e, f, b, u, a, new, sup):
    from motor394 import evaluate as previous

    prev, why, _ = previous(old, m, p, e, f, b, u, a)
    out, reason, audit = policy(prev, m, p, e, f, a["conjunto"], new, sup)
    return out, reason, why, audit
