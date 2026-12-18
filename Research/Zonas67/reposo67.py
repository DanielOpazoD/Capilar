"""El reposo funciona como comprobación óptica. Nunca se usa para definir el T90."""

import numpy as np

from evidencias67 import sample


def check(x, z, t, xy):
    if not (t < -2.15).any():
        return None
    j = int(np.flatnonzero(t >= 0.5)[0])
    pre = t < -2.15
    early = (t >= 0.60) & (t <= 1.5)
    end = t >= 8.85
    pos = xy.copy()
    pos[pre] = np.median(z[:, j : j + 2, :, 5:7], axis=(0, 1))
    # Referencia próxima en el eje de la falange. Se conservan también medidas sin corrección.
    origin = pos[:, :1]
    along = 0.5 * (pos[:, 11:12] - pos[:, 7:8])
    across = 0.5 * (pos[:, 5:6] - pos[:, 9:10])
    offset = np.array([(a, b) for a in [2.25, 2.85, 3.4] for b in [-0.65, 0, 0.65]])
    near = origin + along * offset[None, :, 0:1] + across * offset[None, :, 1:2]
    pixels = sample(x, np.concatenate([pos, near], 1))
    c = 100.0 * np.log((pixels[:, :, 1] + 8.0) / (pixels[:, :, 2] + 8.0))
    raw = c[:, :13]
    shaft = np.median(c[:, 13:], 1, keepdims=True)

    def median(u):
        return np.median(u, 0)

    baseline = median(raw[pre])
    shift = shaft - median(shaft[pre])
    result = {}
    for k, w in enumerate([0.0, 0.65, 1.0]):
        residual = raw - baseline - w * shift
        amp = median(residual[early])

        def level(selection):
            return float(np.sum(median(residual[selection]) * amp) / max(np.sum(amp * amp), 1.0))

        s = np.sum(residual * amp, 1) / max(np.sum(amp * amp), 1.0)
        result.update(
            {
                f"end{k}": level(end),
                f"shift{k}": float(median(shift[end])[0]),
                f"amp{k}": float(np.mean(amp)),
                f"noise{k}": float(np.std(s[end])),
                f"change{k}": level((t > 6.5) & (t < 7.5)) - level(end),
                f"scatter{k}": float(np.std(median(residual[end])[:5])),
                f"before{k}": level((t > 7.75) & (t <= 8.55)),
                f"middle{k}": level((t > 4.5) & (t < 5.5)),
            }
        )
    return result
