"""Cambios por toma, incluidos controles que conservan su falsa alarma."""

import numpy as np
from medicion601 import NEAR

from banco671 import WORK
from evaluar671 import table


def audit(cohort, t, old, new):
    valid = np.isfinite(old)
    if not np.array_equal(valid, np.isfinite(new)):
        raise ValueError("Las admisiones difieren por toma")
    for label, sel in [
        ("llegadas", t <= 8),
        ("controles", np.isposinf(t)),
        ("tardias", np.isfinite(t) & (t > 8)),
    ]:
        ix = valid & sel
        a, b = old[ix], new[ix]
        row = {
            "banco": cohort,
            "grupo": label,
            "cifras": len(a),
            "cerca663C": int((a >= NEAR).sum()),
            "cerca674": int((b >= NEAR).sum()),
            "entran": int(((a < NEAR) & (b >= NEAR)).sum()),
            "salen": int(((a >= NEAR) & (b < NEAR)).sum()),
            "mejoran": None,
            "empeoran": None,
            "iguales": None,
        }
        if label == "llegadas":
            delta = abs(b - t[ix]) - abs(a - t[ix])
            row.update(
                mejoran=int((delta < 0).sum()),
                empeoran=int((delta > 0).sum()),
                iguales=int((delta == 0).sum()),
            )
        yield row


def run():
    components, rows = [], []
    for cohort, path in [
        ("examen", "examen674.npz"),
        ("replica", "replica674/valores.npz"),
    ]:
        with np.load(WORK / path, allow_pickle=False) as d:
            data = tuple(d[k] for k in ["t", "old", "new"])
        rows.extend(audit(cohort, *data))
        components.append(data)
    joint = (np.concatenate(xs) for xs in zip(*components, strict=True))
    rows.extend(audit("conjunto", *joint))
    table(WORK / "Cambios674.csv", rows)


if __name__ == "__main__":
    run()
