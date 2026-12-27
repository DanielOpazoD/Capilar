"""Ensayos adversos en canales cromáticos. Se excluye la base corta, que necesitaría píxeles."""

import numpy as np

from nivel552 import T, truncate

SCENARIOS = ("luzLocal", "derivaReferencia", "rebote", "quietudImpuesta")


def alter(z, kind):
    out = z.copy()
    zones = out[:, :, :81].reshape(len(z), len(T), 9, 9)
    if kind == "quietudImpuesta":
        # Congelar color, no tiempos ni soporte de seguimiento.
        h = np.argmin(abs(T - 1.2))
        zones[:, h:, :, :5] = zones[:, h : h + 1, :, :5]
    else:
        local = np.array([0.12, 0.44, 0.10, 0.4, 1, 0.39, 0.12, 0.45, 0.09])
        u = np.maximum(T - 0.6, 0.0)
        if kind == "luzLocal":
            offset = (1 - np.exp(-u / 1.6))[:, None] * local * 1.1
        elif kind == "derivaReferencia":
            offset = -(1 - np.exp(-u / 2.5))[:, None] * 0.5
            out[:, :, 83] -= offset.T * (10 / 22)
        elif kind == "rebote":
            offset = 0.85 * np.exp(-(((T - 2.75) / 0.48) ** 2))[:, None] * local
        else:
            raise ValueError(kind)
        valid = zones[:, :, :, 5] >= 0.10
        zones[:, :, :, 2] += valid * offset
        zones[:, :, :, 3] += valid * offset
        if kind != "derivaReferencia":
            zones[:, :, :, 4] += valid * offset * (8 / 22)
    return out.clip(-6, 6) * z[:, :, -1:]


def challenge(d):
    from decision556 import decide
    from politica556 import run

    # Un archivo por condición y mano (H.264 CRF18). Sin utilizar las etiquetas.
    keep = np.arange(1, len(d["z"]), 3)
    part = {k: v[keep] if k != "m" else v[1::3] for k, v in d.items()}
    values = {}
    for k in SCENARIOS:
        v = dict(part, z=alter(part["z"], k))
        for mode in ("4", "8"):
            ev = run(v, mode)
            values[f"{k}_{mode}"] = decide(ev, part["base"], mode)["pred"]
    return values


def twins(d):
    """Comparar prefijos genuinos y repetir con una cola intercambiada, a un mismo corte de 1,2 s."""
    from inferir556 import predict

    i = np.arange(len(d["z"])).reshape(-1, 9)[:, :3].ravel()
    a = d["z"][i]
    b = d["z"][i + 3]
    past = T <= 1.20
    unchanged = np.abs(a[:, past] - b[:, past]).max((1, 2)) < 1e-5
    # Parejas artificiales exactamente iguales salvo la cola. Repetir antes de ocultarla.
    c = np.where(past[None, :, None], a, b)
    np.testing.assert_array_equal(truncate(c, [1.2]), truncate(a, [1.2]))
    p, q = predict(a), predict(c)
    diff = np.abs(p[:, :, :, past] - q[:, :, :, past]).max((1, 2, 3, 4))
    assert max(diff) < 2e-5
    return dict(prefijoIgual=unchanged, diferenciaPorFuturo=diff)
