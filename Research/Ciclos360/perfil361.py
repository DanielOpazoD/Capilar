"""Observaciones de una sola película, sin nombres ni variables de simulación."""

import numpy as np
from luz355 import adjusted, representation, settings
from medir355 import measurements
from red355 import estimate
from respaldo357 import strength, supported


def features(z):
    # Señales sin dividir por la amplitud final, para conservar la detención.
    data, curves = measurements(z)
    # El último cruce con tres ventanas posteriores o iguales es a los 9,25 s.
    # El índice 30 corresponde a 8,00 s y 35 a 9,25 s.
    scenarios = np.stack(
        [curves]
        + [estimate(representation(z, settings(), v))["deficit"] for v in (-0.9, 0.9)]
    )
    high = scenarios.max(0)
    low = scenarios.min(0)
    corrected = adjusted(z, settings())
    gross = corrected @ np.array([0.74, 0.26])
    ext, shaft = np.moveaxis(
        z["ref"][:, :, :6].reshape(len(data), 38, 2, 3) @ np.array([-1.0, 0.74, 0.26]),
        2,
        0,
    )
    med = np.median(gross, axis=2)
    noise = np.maximum(0.25, z["noise"])
    amp = np.maximum(noise * 2, np.median(gross[:, :4], axis=(1, 2)))
    spatial = np.median(abs(gross - med[:, :, None]), axis=2)
    dv = gross[:, 26:30].mean(1) - gross[:, 34:38].mean(1)
    dt = np.diff(med[:, 22:], axis=1)

    def change(x):
        return x[:, 26:30].mean(1) - x[:, 34:38].mean(1)

    def late(x):
        return x[:, 34:38].mean(1)

    def bend(x):
        return change(x) - (x[:, 18:22].mean(1) - x[:, 26:30].mean(1))

    extra = {
        "before8": low[:, 30],
        "after8": high[:, 35:38].max(1),
        "crossMargin": np.minimum(low[:, 30] - 0.1, 0.1 - high[:, 35:38].max(1)),
        "lateRange": (high[:, 30:] - low[:, 30:]).mean(1),
        "worstDrop": (scenarios[:, :, 30] - scenarios[:, :, 35:].mean(2)).min(0),
        "actual": np.median(gross[:, 34:], axis=(1, 2)) / amp,
        "slope": change(med) / amp,
        "speed": change(med) / noise,
        "bend": bend(med) / noise,
        "central": change(gross[:, :, :5].mean(2)) / noise,
        "edge": change(gross[:, :, 5:].mean(2)) / noise,
        "green": change(np.median(corrected[:, :, :, 0], axis=2)) / noise,
        "blue": change(np.median(corrected[:, :, :, 1], axis=2)) / noise,
        "step": np.mean(abs(dt) < 0.06, 1),
        "still": np.mean(abs(np.diff(gross[:, 22:], axis=1)) < 0.08, axis=(1, 2)),
        "zones": late(spatial) / noise,
        "rising": np.mean(dv > noise[:, None] * 0.35, 1),
        "activity": np.median(abs(dt), 1) / noise,
        "floor": np.maximum(noise, np.median(abs(dt), 1)) / amp,
        "disagreement": change(ext - shaft) / noise,
        "external": change(ext) / noise,
        "falange": change(shaft) / noise,
        "lightFit": late(z["confidence"][:, :, 0]),
        "d6": curves[:, 21:25].mean(1),
        "d8": curves[:, 29:33].mean(1),
        "end": late(curves),
        "delta": change(curves),
        "curve": bend(curves),
    }
    for i, m in enumerate(data):
        m.update({k: float(v[i]) for k, v in extra.items()})
        m.update(
            eligible=supported(m),
            signal=strength(m),
            span=m["high"] - m["low"],
            diff=abs(m["clock"] - m["t"]),
        )
    return data, curves
