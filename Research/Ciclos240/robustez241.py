"""Sensibilidad analítica del verde a mover el centro, la referencia y la amplitud."""

import numpy as np


def margins(views, when):
    # 5 ubicaciones x 5 señales. El reposo previo vale cero en el log-cociente.
    y = views.reshape(len(views), 38, 5, 5)
    a = y[:, :2].mean(1)
    d = a[:, 0]
    eps = 0.003
    strength = d.clip(0.01)

    def mad(x, axis):
        m = np.median(x, axis, keepdims=True)
        return 1.4826 * np.median(abs(x - m), axis)

    sd = np.hypot(mad(a, 1), 0.05 * strength)
    # Desacuerdo al mover el centro y cambiar de testigo. No dividir por raíz del nº de zonas.
    u = 1 - y[:, :, 0] / strength[:, None]
    spread = mad(u, 2)
    s = np.hypot(mad(y, 2), eps)
    err = np.sqrt(s**2 + ((1 - u) * sd[:, None]) ** 2) / strength[:, None]
    floor = u - np.hypot(err, spread[:, :, None])
    credible = (d >= 0.01) & (d > 2 * sd)
    confirmed = (floor >= 0.90) & credible[:, None]
    sustained = (confirmed[:, 1:] & confirmed[:, :-1]).sum(2)
    post = 0.5 + 0.25 * np.arange(37) >= when[:, None]
    count = (sustained * post).max(1)
    steps = ((sustained >= 2) & post).sum(1)
    k = (np.rint((when - 0.5) / 0.25).astype(int)).clip(0, 37)
    row = np.arange(len(y))
    # Evitar extender el cruce si ya no quedan observaciones.
    # Margen de la cola en unidades logarítmicas. La dispersión de D al mover
    # la región conserva la covariación de inicio y final con el reposo compartido.
    tail = y[:, -4:].mean(1)
    margin = 0.10 * a - tail
    sigma = np.sqrt(mad(margin, 1) ** 2 + mad(y[:, -4:, 0], 1) ** 2 + eps**2)
    lower = margin[:, 0] - sigma
    return np.column_stack(
        [
            credible.sum(1),
            count,
            steps,
            np.median(sd / strength, 1),
            np.median(spread[:, -4:], 1),
            spread[row, k],
            np.median(spread, 1),
            np.median(floor[row, k], 1),
            np.median(floor[:, -4:], (1, 2)),
            (sustained[:, -5:] >= 2).mean(1),
            *[np.mean(u[:, -4:, i], 1) for i in range(5)],
            *lower.T,
            lower[:, 1:].min(1),
            lower[:, 1:].max(1),
            np.median(lower[:, 1:], 1),
        ]
    )
