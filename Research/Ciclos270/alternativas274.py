"""¿El color observado admite a la vez una detención y un cruce? Contraste con curvas de entrenamiento."""

import numpy as np
from scipy.special import softmax, logsumexp
from rutas270 import ROOT, BUILD, T, write
from reticula264 import labels


def train():
    # Dos alternativas por cada mano. Igual peso por mano y estado.
    with np.load(BUILD / "ciclos258/train.npz") as d:
        p = d["pairs"]
        times = d["target"][p[:, 0]]
    assert np.isfinite(times).all()
    y = labels("train")
    curves = y[p[:, :2]].astype(float)
    assert np.all(curves[:, 1].min(1) > 0.0999)
    # Medir la distribución de errores en la selección, que no entrenó el reconstructor.
    with np.load(BUILD / "ciclos258/validation.npz") as d:
        r = d["pairs"].ravel()
    truth = labels("validation")[r]
    measured = np.load(T / "validation274.npz")["res"][r]
    err = measured - truth
    bias = err.mean(0)
    cov = np.cov(err.T)
    # Marginalizar errores comunes de escala, referencia y deriva. Nunca dividir
    # la varianza por el número de ventanas o de zonas.
    scale = truth.mean(0)
    modes = np.stack(
        [np.ones(38) * 0.018, np.linspace(-0.018, 0.018, 38), scale * 0.025]
    )
    cov = (
        0.85 * cov
        + 0.15 * np.diag(np.diag(cov))
        + modes.T @ modes
        + np.eye(38) * 0.003**2
    )
    return dict(reference=curves, clock=times, bias=bias, cov=cov)


def contrast(observed, m, stop=38):
    curves = m["reference"][:, :, :stop]
    # Prueba de sensibilidad. Perturbar el color de reposo en dos puntos
    # porcentuales del intervalo de recuperación entre ambos extremos.
    scale = np.linspace(0, 0.02, stop)
    error = observed[:, :stop] - m["bias"][:stop]
    cov = m["cov"][:stop, :stop]
    norm = np.linalg.inv(np.linalg.cholesky(cov)).T
    library = curves.reshape(-1, stop) @ norm
    time = m["clock"]
    result = []
    for direction in [0, -1, 1]:
        x = (error + direction * scale) @ norm
        dist = (
            (x * x).sum(1)[:, None]
            + (library * library).sum(1)[None, :]
            - 2 * x @ library.T
        ).clip(0)
        # Reducir concentración de pesos por dependencia entre ventanas.
        likelihood = -0.25 * dist.reshape(len(x), len(time), 2)
        evidence = logsumexp(likelihood, axis=1)
        support = evidence[:, 0] - evidence[:, 1]
        posterior = softmax(likelihood[:, :, 0], axis=1)
        t = posterior @ time
        sd = np.sqrt((posterior @ np.square(time) - t * t).clip(0))
        result.append(np.column_stack([support, t, sd, dist.min(1)]))
    a, b, c = result
    return np.column_stack(
        [
            a,
            np.minimum(b[:, 0], c[:, 0]),
            np.maximum(b[:, 0], c[:, 0]),
            abs(b[:, 1] - c[:, 1]),
        ]
    )


def summarize(info, pairs, y, truth):
    i, j = pairs[:, ::2].ravel(), pairs[:, 1::2].ravel()
    near = (y[j].min(1) > 0.1) & (y[j].min(1) < 0.11)
    s = info[:, 0]
    stable = info[:, 4] > 0
    return dict(
        pairs=len(i),
        near=int(near.sum()),
        order=float(np.mean(s[i] > s[j])),
        orderNear=float(np.mean(s[i[near]] > s[j[near]])),
        flip=int(((info[:, 4] < 0) & (info[:, 5] > 0))[pairs.ravel()].sum()),
        positive=int(stable[i].sum()),
        false=int(stable[j].sum()),
        mae=float(np.mean(abs(info[i, 1] - truth[i]))),
    )


if __name__ == "__main__":
    m = train()
    np.savez(ROOT / "Biblioteca274.npz", **m)
    out = {}
    for k in ["validation", "dev"]:
        x = np.load(T / (k + "274.npz"))["res"]
        ref = labels(k)
        out[k] = {}
        with np.load(BUILD / "ciclos258" / (k + ".npz")) as d:
            for stop in [28, 32, 34, 36, 38]:
                f = contrast(x, m, stop)
                out[k][str(stop)] = summarize(f, d["pairs"], ref, d["target"])
                print(k, stop, out[k][str(stop)], flush=True)
            np.save(T / (k + "alt.npy"), f)
    write(ROOT / "Alternativas.json", out)
