"""Regla secundaria del laboratorio. Exige color selectivo y comprueba la vuelta hacia atrás."""

import numpy as np

from serie564 import crossing, sensor


def inspect(t, gap, x, release):
    first = crossing(t, gap, x, release)
    # Evaluación al corte único de 8 s. La primera propuesta y el veto se muestran por separado.
    at = first["cruceOptico"]
    ret = dict(
        original=at,
        cifra=None,
        motivo="sin cruce",
        fraccionCromatica=None,
        retroceso=None,
    )
    if at is None:
        return ret
    use = (t >= release) & (t <= release + 8_000_000)
    z = x[use]
    delta = t[use] - release
    keep = np.isfinite(z[0, :, 0]) & (z[0, :, 0] < -0.18)
    if not keep[6] or keep.sum() < 7:
        return dict(ret, motivo="soporte")
    z = z[:, keep]
    if delta[-1] < 7_950_000 or not np.isfinite(z).all() or gap[use].any():
        return dict(ret, motivo="discontinuidad")
    # Cambio de cada canal en log respecto del reposo. Ángulo respecto a la
    # dirección acromática. Se pretende descartar luz de banda ancha.
    rgb = z[:3].copy()
    rgb[:, :, :2] += rgb[:, :, 2:3]
    start = np.median(rgb, axis=0)
    norm = np.linalg.norm(start, axis=1)
    chrom = np.linalg.norm(start - start.mean(1, keepdims=True), axis=1) / norm.clip(
        0.01
    )
    residual = np.median(z[:, :, 0] / z[0:1, :, 0], axis=1)
    # Un impulso de luz puede cruzar el umbral y revertirse.
    smooth = np.median(np.lib.stride_tricks.sliding_window_view(residual, 5), axis=1)
    back = float(np.max(smooth - np.minimum.accumulate(smooth)))
    fraction = float(np.median(chrom))
    ret.update(fraccionCromatica=fraction, retroceso=back)
    if fraction < 0.55:
        return dict(ret, motivo="cambio común de canales")
    if back > 0.015:
        return dict(ret, motivo="retroceso")
    if np.median(residual[-5:]) > 0.095:
        return dict(ret, motivo="final dudoso")
    return dict(ret, cifra=at, motivo="candidato óptico")


def contrast(doc, release):
    t, gap, x, m = sensor(doc)
    mt = np.array([r["movieUS"] for r in doc["frames"]])
    return dict(
        camara=inspect(t, gap, x, release),
        mov=inspect(t, gap | np.r_[False, np.diff(mt) > 50000], m, release),
    )
