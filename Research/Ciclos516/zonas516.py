"""T90 condicional de la malla óptica. Una matriz por toma sin etiquetas ni gemelos."""

from functools import lru_cache

import numpy as np

TIMES = np.arange(1, 20) * 0.5
CLOSE = 16  # 8,0 s. Las tres observaciones siguientes son de confirmación.
XY = np.stack(np.meshgrid(np.arange(-2, 3), np.arange(-2, 3)), axis=-1).reshape(25, 2)
INNER = np.max(abs(XY), axis=1) <= 1


@lru_cache(maxsize=1)
def _bank():
    """Cada curva comienza en déficit 1 y D(t90)=0,1."""
    grid = np.arange(10, 93) * 0.125
    shapes = []
    for latency in (0.10, 0.35):
        u = np.maximum(TIMES[None, :] - latency, 0) / (grid[:, None] - latency)
        for power in (0.8, 1.0, 1.2, 1.4, 1.6):
            shapes.append(10.0 ** (-(u**power)))
        for power in (1.9, 2.4, 3.0, 3.5):
            shapes.append(1 / (1 + 9 * u**power))
        for ratio, mix in ((3, 0.4), (4, 0.65), (6, 0.45)):
            a, b = 0.0, 1.0
            for _ in range(40):
                z = (a + b) * 0.5
                if mix * z**ratio + (1 - mix) * z < 0.1:
                    a = z
                else:
                    b = z
            shapes.append(mix * z ** (ratio * u) + (1 - mix) * z**u)
    return np.concatenate(shapes), np.tile(grid, len(shapes))


def _empty(reason):
    return dict(
        n=0,
        time=None,
        times=[None] * 25,
        spread=None,
        event=0.0,
        late=0.5,
        reason=reason,
        confirmed=False,
        coverage=0.0,
        deficit8=None,
        end=None,
        drop=None,
        noise=None,
        center=None,
        referenceSpread=None,
        curve=[None] * 19,
        weights=[0.0] * 25,
        width=None,
        agreement=None,
        coreEnd=None,
        edgeEnd=None,
    )


def _crossing(d):
    idx = np.flatnonzero(d <= 0.1)
    if not len(idx) or not idx[0]:
        return None
    i = idx[0]
    return float(TIMES[i - 1] + 0.5 * (d[i - 1] - 0.1) / (d[i - 1] - d[i]))


def _fit(raw, ok):
    """Ajuste por celda con amplitud libre. Los huecos no aportan a la pérdida."""
    models, grid = _bank()
    x = raw[:CLOSE].T
    mask = ok[:CLOSE].T
    norm = x[:, 0:1].copy()
    first = mask.argmax(1)
    norm[:, 0] = x[np.arange(len(x)), first]
    norm = np.maximum(norm, 0.01)
    y = x / norm
    # Los destellos puntuales muy alejados de los dos vecinos se recortan.
    interior = mask[:, 1:-1] & mask[:, :-2] & mask[:, 2:]
    delta = abs(np.diff(y, 2, axis=1))
    noise = np.array(
        [
            0.6 * np.median(d[m]) if m.sum() >= 5 else np.inf
            for d, m in zip(delta, interior, strict=True)
        ]
    )
    sd = noise.clip(0.012, 0.08)
    w = mask.astype(float)
    w[:, 1:-1] *= np.where(
        interior & (delta > np.maximum(0.09, 5 * sd[:, None])), 0.15, 1.0
    )
    w *= 1 / (sd[:, None] ** 2 + (0.028 * y) ** 2)
    f = models[:, :CLOSE].T
    # Mínimos cuadrados perfilados, sin suponer que la primera muestra es el máximo.
    a = w @ (f * f)
    b = (w * y) @ f
    gain = (b / a.clip(1e-6)).clip(0.55, 3.5)
    cost = gain * (a * gain - 2 * b)
    p = np.exp((cost - cost.min(1, keepdims=True)) * (-0.38))
    p /= p.sum(1, keepdims=True)
    profile = p @ models
    mu = p @ grid
    width = np.sqrt(np.maximum(0, p @ (grid**2) - mu**2))
    height = (p * gain).sum(1, keepdims=True) * norm
    rmse = np.sum(
        abs(raw[:CLOSE].T / height - profile[:, :CLOSE]) * mask, axis=1
    ) / mask.sum(1)
    return profile, mu, width, height[:, 0], noise, rmse


def _sigmoid(x):
    return float(1 / (1 + np.exp(-np.clip(x, -25, 25))))


def predict(x):
    if (
        not isinstance(x, np.ndarray)
        or x.shape != (19, 372)
        or not np.isfinite(x).all()
    ):
        raise ValueError("Se espera una toma finita con 19 observaciones y 372 canales")
    a = x[:, 248:364].astype(float).reshape(19, 29, 4)
    mask = a[..., 3] > 0.5
    # datos470 almacena log(cuadro/reposo) en BGR por la lectura con OpenCV.
    signal = np.where(mask, a[:, :, 1] - 0.75 * a[:, :, 2], 0.0)
    # Mantener las mismas referencias laterales cuando sea posible.
    ref = mask[:CLOSE, 25:].sum(0) >= 10
    if ref.sum() < 2:
        return _empty("sin referencias laterales")
    use = ref & mask[:, 25:]
    drift = np.zeros(19)
    dev = np.zeros(19)
    for i in range(19):
        if use[i].sum() >= 2:
            d = signal[i, 25:][use[i]]
            drift[i] = np.median(d)
            dev[i] = np.median(abs(d - drift[i]))
    visible = mask[:, :25] & (use.sum(1) >= 2)[:, None]
    row = np.flatnonzero((visible[:4].sum(1) >= 10) & (visible[:4, INNER].sum(1) >= 4))
    if len(row) == 0:
        return _empty("centro no visible al inicio")
    first = int(row[0])
    z = signal[:, :25] - drift[:, None]
    peak = float(np.median(z[first, INNER & visible[first]]))
    if peak < 0.04:
        return _empty("sin contraste central")
    # Corrección suave de no linealidad en el dominio del logaritmo.
    beta = 0.40 + 0.60 * np.clip((peak - 0.14) / 0.20, 0.0, 1.0)
    raw = np.expm1(beta * z.clip(-0.35, 0.60)) / beta
    visible[:first] = False
    anchor = visible[first] & (z[first] >= max(0.025, 0.32 * peak))
    select = anchor & (visible[:CLOSE].sum(0) >= 11) & (visible[12:16].sum(0) >= 3)
    if select.sum() < 6:
        return _empty("huella inicial insuficiente")
    fit, mu, width, height, noise, error = _fit(raw[:, select], visible[:, select])
    valid = (
        (noise <= 0.12)
        & (error <= 0.09)
        & (width < 2)
        & (mu < 10.7)
        & (height >= 0.025)
    )
    ids = np.flatnonzero(select)[valid]
    if len(ids) < 6 or INNER[ids].sum() < 2:
        return _empty("celdas estables insuficientes")
    fit, mu, width, height, noise, error = [
        v[valid] for v in (fit, mu, width, height, noise, error)
    ]
    # Pesos congelados a los ocho. Se atenúan amplitudes y dispersiones extremas.
    w = np.clip(height / np.median(height), 0.45, 1.65) / (
        1 + (error / 0.055) ** 2 + (noise / 0.07) ** 2
    )
    w /= w.sum()
    global_curve = w @ fit
    time = _crossing(global_curve)
    times = [None] * 25
    weights = [0.0] * 25
    for i, j in enumerate(ids):
        times[j] = float(mu[i])
        weights[j] = float(w[i])
    inner = w * INNER[ids]
    center = _crossing((inner / inner.sum()) @ fit)
    spread = float(np.quantile(mu, 0.75) - np.quantile(mu, 0.25))
    uncertainty = float(np.sqrt(w @ (width**2)))
    d8 = float(global_curve[15])
    mixed = float(w @ (mu >= 8))
    late = _sigmoid((d8 - 0.1) / max(0.005, 0.016 * uncertainty, 0.006 * spread))
    out = dict(
        _empty("sin corroboración posterior"),
        n=len(ids),
        time=time,
        times=times,
        spread=spread,
        late=late,
        deficit8=d8,
        curve=global_curve.tolist(),
        weights=weights,
        width=uncertainty,
        center=center,
        agreement=mixed,
    )
    # Corroborar con soporte espacial común. No reestimar el reloj.
    shared = visible[15:, ids].all(0)
    mass = float(w @ shared)
    out["coverage"] = mass
    if mass < 0.65 or shared.sum() < 5:
        return out
    v = w * shared / mass
    obs = raw[:, ids] / height
    residual = obs - fit.T
    # Recorte de residuos, sin sustituir celdas ausentes por valores nulos.
    med = np.median(residual[15:, shared], axis=1, keepdims=True)
    bias = (med + np.clip(residual[15:] - med, -0.07, 0.07)) @ v
    predicted = fit.T[15:] @ v
    observed = predicted + bias
    end = float(observed[-2:].mean())
    decline = float(observed[0] - end)
    rebound = float(max(0.0, observed[-1] - observed[-2]))
    agreement = float(v @ (obs[-2:].mean(0) < 0.1))
    past = residual[8:16][:, shared]
    ok = visible[8:16][:, ids][:, shared]
    err = float(
        np.median(
            [abs(np.median(d[m])) for d, m in zip(past, ok, strict=True) if m.any()]
        )
    )

    def region_end(region):
        inside = shared & region
        if inside.sum() < 2:
            return None
        return float(np.median(obs[-2:, inside].mean(axis=0)))

    core = region_end(INNER[ids])
    edge = region_end(~INNER[ids])
    ref_noise = float(np.median(dev[12:]) / np.median(height))
    sd = max(0.007, err, 0.5 * ref_noise, 0.4 * float(np.median(noise)))
    target = float(predicted[-2:].mean())
    vs_stop = (abs(end - max(0.106, target)) - abs(end - target)) / sd
    event = _sigmoid(
        0.68 * (0.10 - end - 0.5 * rebound) / sd
        + 0.6 * vs_stop
        + 0.32 * np.clip((decline - 0.015) / sd, -2, 2)
        + 1.5 * (agreement - 0.5)
    )
    confirmed = bool(
        time is not None
        and core is not None
        and edge is not None
        and max(core, edge) < 0.10
        and event >= 0.9
        and end + sd < 0.10
        and max(observed[-2:]) < 0.10
        and abs(target - end) <= max(0.025, 1.8 * sd)
        and sd < 0.035
        and agreement >= 0.55
    )
    out.update(
        event=event,
        confirmed=confirmed,
        end=end,
        drop=decline,
        noise=sd,
        referenceSpread=ref_noise,
        coreEnd=core,
        edgeEnd=edge,
        reason="cruce regional corroborado"
        if confirmed
        else "cierre regional incierto",
    )
    return out
