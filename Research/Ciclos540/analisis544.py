"""Mediciones disponibles por prefijo. Las referencias geométricas se usan solo para evaluación."""

import numpy as np
from optica538 import WINDOWS, length, endpoint
from diagnostico538 import pack
from lector538 import single
from inferir543 import predict


def measure(x, m):
    p = predict(x)
    raw = pack(x, m, p[:, :, :, :4])
    # Memoria independiente del corte del simulador, fijada a tres segundos medidos.
    memory = np.zeros((len(m), 125))
    for i, r in enumerate(m):
        n = length(x[i], dict(pre=r["onset"], onset=r["onset"]), 3)
        if n < 84:
            continue
        u = x[i, :n]
        v = single(u, r, p[i, :, :, :4])
        if v is None:
            continue
        memory[i] = np.r_[
            v,
            p[i, 2:, n - 10 : n, 4].mean(),
            r["confidence"],
            r["second"],
            r["veto"],
            (u[7:, 99:124].min(0) > 0.35).mean(),
            u[:, 145].mean(),
            u[0, 143],
        ]
    out = []
    for j, k in enumerate(WINDOWS):
        a = []
        for i, r in enumerate(m):
            n = length(x[i], r, k)
            u = x[i, : max(n, 1)]
            valid = u[7:, 99:124] if n > 7 else u[:, 99:124]
            support = (valid.min(0) > 0.35).mean()
            evidence = p[i, 2:, max(0, n - 10) : max(1, n), 4].mean()
            a.append(
                np.r_[
                    raw[j, i],
                    evidence,
                    r["confidence"],
                    r["second"],
                    r["veto"],
                    support,
                    u[:, 145].mean(),
                    u[0, 143],
                    memory[i] if u[-1, 140] > 3.7 else np.zeros(125),
                ]
            )
        out.append(a)
    return np.array(out)


def anatomy(m, g, t, k):
    ok = []
    for r, b, a in zip(m, g, t):
        v = (
            (a >= 0.6)
            & (a + r["onset"] - r["pre"] <= endpoint(r, k) + 1e-5)
            & (b[:, 0] > 0)
        )
        same = (b[:, 1] >= 0.8) & (b[:, 3] <= 1)
        ok.append(v.sum() >= 5 and same[v].mean() >= 0.8)
    return np.array(ok)


def objective(m, k):
    y = np.array([r["T"] or 0 for r in m])
    return y, (y > 0) & (y <= np.array([endpoint(r, k) for r in m]))


if __name__ == "__main__":
    from datos543 import read_groups
    from grupos544 import WORK, DEV
    import json

    x, m, g = read_groups(DEV + ["r1", "r2"])
    d = measure(x, m)
    np.savez_compressed(
        WORK / "cal.npz",
        a=d,
        meta=json.dumps(m),
        ok=np.stack([anatomy(m, g, x[:, :, 140], k) for k in WINDOWS]),
    )
