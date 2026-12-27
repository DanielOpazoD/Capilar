"""Contrastar el reloj estimado con el déficit cromático en la fase de recuperación que predice."""

import numpy as np


def phase(x, clock):
    # Tres mediciones de déficit y la desviación geométrica. Todas en tiempo de cámara.
    z = x[:, :, [0, 7, 12, 35, 30, 31, 36, 37, 38, 49]].copy()
    z[:, :, :3] /= np.minimum(-0.18, z[:, 0:1, :3])
    z[:, :, :4] = z[:, :, :4].clip(-0.5, 1.8)
    time = clock.clip(0.6, 8.0)[:, None]
    # Ajustar la forma con las muestras anteriores al 80 % del tiempo candidato.
    t = np.arange(101, dtype="f")[None, :] / 10
    u = t / time
    level = z[:, :, 1].clip(0.065, 0.96)
    use = (u > 0.08) & (u < 0.8) & (level > 0.09) & (level < 0.93)
    lx = np.log(u.clip(0.02, None))
    ly = np.log(-np.log10(level))
    power = ((lx * ly * use).sum(1, keepdims=True) + 1.15) / (
        (lx * lx * use).sum(1, keepdims=True) + 1.0
    )
    power = power.clip(0.55, 2.25)
    expected = 10 ** (-(u**power))
    # Medir la desviación en ventanas ligadas al tiempo predicho y al reloj absoluto.
    delta = z[:, :, :4] - expected[:, :, None]
    ds = np.concatenate(
        (
            z,
            delta,
            expected[:, :, None],
            np.broadcast_to(power, expected.shape)[:, :, None],
        ),
        axis=2,
    )
    smooth = np.cumsum(np.pad(ds, ((0, 0), (2, 2), (0, 0)), mode="edge"), 1)
    smooth = (
        smooth[:, 2:]
        - np.concatenate((np.zeros_like(smooth[:, :1]), smooth[:, :-3]), 1)
    ) / 3
    row = np.arange(len(x))[:, None]

    def interp(r):
        f = np.clip(r * 10, 0, 100)
        b = f.astype(int)
        a = (f - b).astype("f")[:, :, None]
        return smooth[row, b + 1] * (1 - a) + smooth[row, np.minimum(101, b + 2)] * a

    near = interp(time + np.linspace(-2.0, 2.0, 21, dtype="f"))
    relative = interp(time * np.linspace(0.0, 1.25, 21, dtype="f"))
    return np.concatenate((near, relative, delta[:, ::5]), 2).astype("f")
