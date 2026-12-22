"""Ruido de manos distintas sobre las dos colas. Diagnóstico de estrés, sin calibración."""

from gemelos253 import development, twins, CUT
from contrafactual254 import forecast, learn
from rutas252 import ROOT, DEV, write
from limite255 import empirical
import numpy as np


def placebo(a, b, val):
    # Proyección usando únicamente el testigo de falange para discriminar los brazos.
    def design(x):
        return (
            x[:, CUT:, 7:10] - x[:, CUT - 4 : CUT, 7:10].mean(1, keepdims=True)
        ).reshape(len(x), -1)

    A, B = design(a), design(b)
    cov = np.cov(np.vstack([A[~val], B[~val]]).T)
    axis = np.linalg.solve(
        cov + 0.05 * np.eye(len(cov)) * np.trace(cov) / len(cov), (A - B)[~val].mean(0)
    )
    return (A - B)[val] @ axis


def experiment():
    f, pairs = development()
    x = f["profile"]
    folds = f["g"][pairs[:, 0]]
    a, b = twins(x, pairs)
    rng = np.random.default_rng(254)
    res = np.zeros((len(a), 5))
    report = {}
    for k in DEV:
        val = folds == k
        model = learn(x, pairs[~val])
        ma, mb, u = forecast(a[val], model)
        v = forecast(b[val], model)[2]
        axis = (ma - mb) @ np.linalg.inv(model["cov"])
        mid = (ma + mb) * 0.5
        # Cada brazo recibe un residuo contiguo de otra mano, de la misma campaña omitida.
        # No se recorta ni se barajan muestras en el tiempo. No se supone que sea ruido puro.
        donors = pairs[val, 2]
        take = rng.integers(0, 2, len(donors)).astype(bool)
        noise = np.where(take[:, None], u - ma, v - mb)
        noise -= noise.mean(0)
        j = rng.integers(len(donors), size=(2, len(donors)))
        while True:
            bad = (
                (donors[j[0]] == donors)
                | (donors[j[1]] == donors)
                | (donors[j[0]] == donors[j[1]])
            )
            if not bad.any():
                break
            j[:, bad] = rng.integers(len(donors), size=(2, bad.sum()))

        def score(y):
            return ((y - mid) * axis).sum(1)

        res[val] = np.column_stack(
            [
                score(u),
                score(v),
                score(u + noise[j[0]]),
                score(v + noise[j[1]]),
                placebo(a, b, val),
            ]
        )
        row = {}
        for col in [0, 2]:
            y, n = res[val, col : col + 2].T
            # Descriptivo en la curva ROC de cada campaña. No se transfiere al lector.
            cut = np.quantile(n, 0.99, method="higher")
            row[str(col)] = dict(
                sensitivity=float((y > cut).mean()), fp=float((n > cut).mean())
            )
        report[k] = row

    def summary(d):
        return empirical(d, pairs[:, 2])

    out = dict(
        campaign=report,
        original=summary(res[:, 0] - res[:, 1]),
        donor=summary(res[:, 2] - res[:, 3]),
        shaft=summary(res[:, 4]),
    )
    write(ROOT / "Trasplante255.json", out)
    print(out)


if __name__ == "__main__":
    experiment()
