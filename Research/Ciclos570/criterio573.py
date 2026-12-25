"""Criterio cerrado en desarrollo. La salida es exclusivamente un candidato de laboratorio."""

import numpy as np
from inferir573 import stats


def criteria(x, p):
    score, time, error, final, sd = stats(p)
    # Fracción de contraste corregido que ha regresado. Misma amplitud y ventana en toda la serie.
    amp = -x[:, 0, 55]
    den = np.maximum(0.10, amp)
    fraction = 1 + x[:, :, 55] / den[:, None]
    noise = x[:, 0, 51] / den
    end = fraction[:, -6:].mean(1)
    spread = fraction[:, -9:].std(1)
    local = x[:, -5:, 58].mean(1)
    # Última salida por debajo del 90 %. No extrapolar si la serie acaba sin cruzar.
    last = np.where(fraction < 0.90, np.arange(81), -1).max(1)
    crossing = (last + 1) * 0.1
    loose = (score > 0.82) & (final >= 0.90) & (sd < 0.20) & (time > 0) & (time <= 8)
    checks = [
        ("serie incompleta", np.isfinite(x).all((1, 2)) & np.isfinite(p).all(1)),
        ("sin giro sincronizado", x[:, 0, 48] > 0.5),
        ("giro insuficiente en reposo", x[:, 0, 49] >= 0.013),
        ("contraste bajo", amp > 0.23),
        ("error óptico en reposo", noise < 0.045),
        ("desacuerdo de las redes", loose),
        (
            "cruce no sostenido",
            (last >= 0) & (last <= 77) & (end > 0.90 + np.maximum(0.016, 1.5 * noise)),
        ),
        ("dispersión de zonas o cola", (abs(end - local) < 0.06) & (spread < 0.03)),
        ("relojes incompatibles", abs(crossing - time) < 0.6),
    ]
    reason = np.select(
        [~value for _, value in checks],
        [label for label, _ in checks],
        default="aceptada",
    )
    emit = reason == "aceptada"
    return dict(
        emit=emit,
        candidate=np.where(emit, time, np.nan),
        loose=loose,
        reason=reason,
        internal=time,
        crossing=crossing,
        rank=score,
        noise=noise,
        sd=sd,
        contrast=amp,
        end=end,
        errNet=error,
    )


def diagnose(x, p):
    r = criteria(x, p)
    return [
        dict(
            estado=str(r["reason"][i]),
            candidato=round(float(r["candidate"][i]), 3) if r["emit"][i] else None,
            dispersionSegundos=round(float(r["sd"][i]), 3),
            ruidoRelativo=round(float(r["noise"][i]), 4),
        )
        for i in range(len(p))
    ]
