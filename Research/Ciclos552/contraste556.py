"""Contrastar el pronóstico y la persistencia por zona en las 64 manos nuevas."""

import json
import time

import numpy as np

from evaluar556 import HERE, avg, digest


def predictions():
    from campos552 import WORK
    from dinamica554 import indicators
    from inferir556 import predict
    from matrices552 import prepared
    from nivel552 import T, regional, truncate
    from politica556 import verify
    from respaldo556 import NEW

    verify()
    target = WORK / "respaldo/niveles.npz"
    for _ in range(400):
        if all((WORK / f"mapas/{s}.npz").exists() for s in NEW):
            break
        time.sleep(4)
    zs, ab, m = zip(*(prepared(s) for s in NEW))
    z = np.concatenate(zs)
    short = truncate(z, [2.0])
    ev = indicators(short, np.concatenate(ab), sum(m, []), predict(short))
    a, q = regional(short)
    w = q * (T[None, :, None] >= ev["end"][:, None, None] - 0.20001)
    now = (a * w).sum(1) / w.sum(1).clip(0.01)
    weight = ev["hit"][:, None]
    final = ev["forecastZones"]
    mixture = weight * now + (1.0 - weight) * final
    np.savez_compressed(target, now=now, final=final, mixture=mixture, weight=weight)
    signature = digest(target)
    from verdad556 import optical

    goal, ok = optical(z)
    values = dict(mask=ok & (w.sum(1) > 0.1), late=goal, signature=signature)
    with np.load(target) as f:
        values.update({k: f[k] for k in f.files})
    np.savez_compressed(HERE / "Contraste556.npz", **values)


def measure():
    with np.load(HERE / "Contraste556.npz", allow_pickle=False) as f:
        result = {}
        for j, label in enumerate(["llega", "detenida", "nula"]):

            def by_hand(z):
                return z.reshape(64, 3, 3, 9)[:, j]

            mask = by_hand(f["mask"])
            counts = mask.sum((1, 2))
            k = counts > 0
            errors = {
                name: (
                    (by_hand(abs(f[name] - f["late"])) * mask).sum((1, 2))
                    / counts.clip(1)
                )[k]
                for name in ["now", "final", "mixture"]
            }
            indices = np.random.default_rng(556).integers(0, k.sum(), (10000, k.sum()))

            def ci(ref):
                delta = (errors["mixture"] - errors[ref])[indices].mean(1)
                return np.quantile(delta, [0.025, 0.975]).tolist()

            result[label] = dict(
                manos=int(k.sum()),
                zonas=int(counts.sum()),
                mae={n: avg(v) for n, v in errors.items()},
                frenteAMedia=ci("now"),
                frenteARed=ci("final"),
            )
    (HERE / "Contraste556.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    return result


if __name__ == "__main__":
    import sys

    if "--inferir" in sys.argv:
        predictions()
    print(measure())
