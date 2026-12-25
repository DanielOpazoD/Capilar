"""Estimación por mínimos cuadrados perfilados. Se ajustan por separado el giro y el nivel basal."""

import numpy as np


def solve(x, prior):
    # Curva temporal común a dos canales de color, respuesta distinta por canal.
    n, k = x.shape[:2]
    pose = x[:, :, 46:48]
    t = np.arange(k) * 0.1
    logtime = np.log(np.maximum(0.00001, t))[None]
    signal = -x[:, :, 55:57]
    amp = np.maximum(0.14, signal[:, 0, :1])
    y = signal / amp[:, None, :]
    # En cámaras quietas ajustar sin obligar a que el giro explique una parte mínima.
    # La regularización sobre los ángulos evita extrapolar una calibración sin rango.
    static = np.linalg.norm(pose, axis=2).max(1) < 0.075
    basis = np.concatenate([np.ones((n, k, 1)), pose], axis=2)
    bt = basis.transpose(0, 2, 1)
    reg = np.diag([prior, 0.002, 0.002])[None]
    project = np.linalg.solve(bt @ basis + reg, bt)

    def rem(z):
        return z - basis @ (project @ z)

    ry = rem(y)
    pars = np.tile(np.log([4.9, 1.24]), (n, 1))
    for it in range(9):
        l = logtime - pars[:, :1]
        shape = np.exp(pars[:, 1:2])
        a = np.log(10) * np.exp(l * shape)
        a[:, 0] = 0
        f = np.exp(-a)
        df = f * a * shape
        trio = np.stack([f, df, -l * df], 2)
        design = rem(trio)
        b = trio.transpose(0, 2, 1) @ ry
        m = trio.transpose(0, 2, 1) @ design
        scale = b[:, :1] / (m[:, :1, :1] + 1e-9)
        hessian = m[:, 1:, 1:] - m[:, 1:, :1] @ m[:, :1, 1:] / (m[:, :1, :1] + 1e-9)
        r = b[:, 1:] - m[:, 1:, :1] * scale
        weight = (scale**2).sum(2, keepdims=True)
        step = np.linalg.solve(
            hessian * weight + 0.001 * np.eye(2), r @ scale.transpose(0, 2, 1)
        )
        if it < 8:
            pars += step[:, :, 0].clip(-0.48, 0.48)
            pars[:, 0] = np.clip(pars[:, 0], np.log(0.65), np.log(12.5))
            pars[:, 1] = np.clip(pars[:, 1], np.log(0.51), np.log(2.4))
    d = np.exp(pars[:, 0])
    coeff = project @ (y - f[:, :, None] * scale)
    recovered = y - basis @ coeff
    curve = (recovered * scale).sum(2) / np.maximum(weight[:, 0], 1e-5)
    residual = curve - f
    rms = np.mean(residual**2, 1) ** 0.5
    # Desviación temporal aproximada, no un intervalo con cobertura garantizada.
    spread = d * rms * np.sqrt(np.linalg.inv(hessian + 1e-6 * np.eye(2))[:, 0, 0])
    offset = np.linalg.norm(coeff[:, 0], axis=1)
    loss = np.maximum(0, 0.10 - f)
    # Si el cambio se hubiera detenido al 90 %, ¿cuánto diverge del segmento observado?
    tail = (loss * (loss - 2 * residual)).sum(1) / (0.000025 + rms**2)
    # Fechar el cruce con el ajuste. Exigir evidencia de descenso en la parte final.
    slope = curve[:, -12:-7].mean(1) - curve[:, -5:].mean(1)
    below = curve[:, -6:].mean(1)
    recent = np.abs(residual[:, -10:].mean(1))
    return {
        "d": d,
        "static": static,
        "shape": shape[:, 0],
        "rms": rms,
        "offset": offset,
        "spread": spread,
        "tail": tail,
        "slope": slope,
        "below": below,
        "recent": recent,
        "scale": scale[:, 0, 0],
        "f": f,
    }


def block(x):
    valid = (
        np.isfinite(x).all((1, 2)) & (x[:, 0, 48] > 0.5) & (x[:, :, 39].min(1) > 0.5)
    )
    a = np.nan_to_num(x.astype(float), posinf=0, neginf=0)
    metric = solve(a, 2.0)
    tight = solve(a, 50.0)
    f = metric.pop("f")
    diff = abs(tight["d"] - metric["d"])
    amp = np.maximum(0.10, -a[:, 0, 55])
    # ¿Hay un cambio de forma con el avance, reproducible entre bloques?
    # Descontar la huella fija con el mismo brillo variable antes de medir el gradiente.
    guide = a[:, :, 26] / amp[:, None]
    grad = a[:, :, 29:31] / amp[:, None, None]
    phase = f * (1 - f)
    X = np.stack([np.ones_like(f), guide, phase], 2)
    coef = np.linalg.solve(
        X.transpose(0, 2, 1) @ X + np.eye(3) * 1e-7, X.transpose(0, 2, 1) @ grad
    )
    spatial = np.linalg.norm(coef[:, 2], axis=1)
    scatter = np.sqrt(np.mean((grad - X @ coef) ** 2, (1, 2)))
    # Contraste de textura en bloques sucesivos de 0,5 s.
    blocks = a[:, 1:, 40].reshape(len(a), -1, 5).mean(2)
    tex = abs(blocks).max(1) / np.maximum(0.10, a[:, 0, 57])
    movement = np.linalg.norm(a[:, :, 46:48], axis=2).max(1)
    noise = np.where(metric["static"], a[:, 0, 50], a[:, 0, 51]) / amp
    return dict(
        metric,
        valid=valid,
        amp=amp,
        noise=noise,
        spatial=spatial,
        scatter=scatter,
        purity=spatial / np.maximum(0.002, scatter),
        delta=diff,
        tight=tight["d"],
        tex=tex,
        motion=movement,
        low=tight["below"],
        fixed=tight["tail"],
    )


def profile(x):
    x = np.asarray(x)
    if x.ndim != 3 or x.shape[1] not in (81, 101) or x.shape[2] != 60:
        raise ValueError("Se requieren series de 81 o 101 instantes")
    items = [block(x[i : i + 320]) for i in range(0, len(x), 320)]
    return {k: np.concatenate([z[k] for z in items]) for k in items[0]}
