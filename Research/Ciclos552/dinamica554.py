"""Confirmación a partir de predicciones hechas previamente y del movimiento observado."""

import numpy as np

from fisica554 import fit
from nivel552 import T, average, regional


def indicators(z, anchor, m, p):
    n = len(z)
    assert p.shape == (n, 4, 4, len(T), 16)
    h = np.where(z[:, :, -1] > 0.5, np.arange(len(T)), -1).max(1)
    last = T[h.clip(0)]
    ids = np.arange(n)

    def at(j):
        return p.transpose(0, 3, 1, 2, 4)[ids, np.maximum(0, j)]

    x = at(h)
    mean = x.mean(2)
    # Las 12 redes con supervisión del futuro proponen una estimación. No ven la cola real.
    focus = x[:, 1:].reshape(n, 12, 16)
    consensus = np.median(focus, 1)
    event, hit, clock, level, advance, stable = consensus[:, :6].T
    spread = focus[:, :, 2].std(1)
    # La señal a +0,4 s se predice desde la observación que ya ha vencido.
    before = np.maximum(0, np.searchsorted(T, last - 0.4 + 1e-6, side="right") - 1)
    at_due = at(before)[:, 1:].mean((1, 2))
    signal = average(z)
    delta = signal[ids, h.clip(0)] - signal[ids, before]
    surprise = abs(delta - at_due[:, 4])
    error_rate = np.zeros(n)
    valid = np.zeros(n)
    horizon = np.searchsorted(T + 1e-6, T + 0.4)
    past = p[:, 1:, :, :, 4].mean((1, 2))
    for j, k in enumerate(horizon):
        if k >= len(T) or j < 6:
            continue
        mask = (h >= k) & (z[:, j, -1] > 0.5)
        error_rate += mask * abs(signal[:, k] - signal[:, j] - past[:, j])
        valid += mask
    error_rate /= np.maximum(valid, 1)
    c, w = regional(z)
    a = ids[:, None]
    lag = np.maximum(0, h[:, None] - np.arange(3))
    end_color = (c[a, lag] * w[a, lag]).sum(1) / w[a, lag].sum(1).clip(0.05)
    q = w[a, lag].min(1)
    mass = q.sum(1)
    q = q / mass[:, None].clip(0.01)
    finish = consensus[:, 7:]
    projection = (finish * q).sum(1)
    amp = np.maximum(0.12, abs(projection))
    remain = ((finish - end_color) * q).sum(1) / amp
    discord = (np.abs(finish - end_color) * q).sum(1) / amp
    change = (abs(finish - at_due[:, 7:]) * q).sum(1) / amp
    unc = (focus[:, :, 7:].std(1) * q).sum(1) / amp
    # Todas las medidas de sensibilidad proceden del prefijo.
    physics = fit(z)
    prior, lo, hi, sensitivity, width, scale, residual, bend, quality, upper, mass0 = (
        physics[:, :11].T
    )
    trend, noise, disp, equiv, agree, tail, observed, zones = physics[:, 11:].T
    # El límite de ±3 % es una hipótesis exigente del experimento. No equivale a perfusión total.
    local = (
        (equiv > 0)
        & (abs(residual) < 0.03)
        & (abs(tail - projection) < 0.03 * amp)
        & (agree > 0.55)
    )
    supported = (bend > 0.15) & (sensitivity < 0.15) & (width <= 0.20)
    # Comprobar si la propuesta persistió en tres momentos de observación.
    recent = np.stack([at(h - j)[:, 1:].mean((1, 2)) for j in range(3)], 1)
    sustained = recent[:, :, 1].min(1)
    shift = np.ptp(recent[:, :, 2], axis=1)
    motion = np.where(z[:, :, -1] > 0.5, z[:, :, 84], np.nan)
    flow = np.nansum(motion, 1) / np.maximum(h + 1, 1)
    foot = anchor[:, :, 2]
    contact = (foot * anchor[:, :, 0]).sum(1) / foot.sum(1).clip(0.01)
    bleach = (foot * anchor[:, :, 1]).sum(1) / foot.sum(1).clip(0.01)
    good = np.array(
        [
            r["onset"] >= 0.55
            and r["quality"] >= 4
            and not r["veto"]
            and r["confidence"] >= 0.90
            and r["second"] <= 0.05
            for r in m
        ]
    )
    anatomy = (
        good
        & (flow > 0.36)
        & (contact > 0.58)
        & (foot.sum(1) > 15)
        & (zones >= 4)
        & (mass > 0.65)
    )
    enough = (
        (h >= 12)
        & (event > 0.80)
        & (level > 0.78)
        & (clock > 0.32)
        & (clock < last - 0.10)
        & (observed > 0.10)
    )
    ok = anatomy & enough
    return dict(
        features=np.column_stack(
            [
                event,
                hit,
                clock,
                level,
                stable,
                advance,
                shift,
                sustained,
                spread,
                focus[:, :, 1].std(1),
                focus[:, :, 3].std(1),
                last - clock,
                np.abs(clock - prior),
                surprise,
                error_rate,
                delta,
                projection,
                remain,
                discord,
                change,
                unc,
                contact,
                bleach,
                flow,
                mass,
                quality,
                local,
                supported,
                mean[:, :, :4].reshape(n, -1),
                physics,
            ]
        ).astype("f"),
        end=last,
        ok=ok,
        net=clock,
        posterior=prior,
        equivalent=local,
        robust=supported,
        slope=trend,
        noise=noise,
        spread=spread,
        progress=level,
        hit=hit,
        event=event,
        steady=stable,
        shift=shift,
        agree=agree,
        sustained=sustained,
        projection=projection,
        change=change,
        residual=remain,
        unc=unc,
        surprise=surprise,
        error_rate=error_rate,
        forecast=at_due[:, 4],
        delta=delta,
        tail=tail,
        lower=lo,
        upper=hi,
        priorSensitivity=sensitivity,
        bend=bend,
        rawClock=mean[:, :, 2],
        rawScore=mean[:, :, 1],
        forecastZones=finish,
    )
