"""Reloj local que pondera la evidencia del final sin usar la duración programada al inferir."""

from reloj260 import paired_fit, transform
from riesgo261 import proposal
import numpy as np
from scipy.special import expit


def features(a, d, q, z, dt, c, signal, opt, alt, net, mean, sigma, prob, risk):
    t = a["t"]
    dates = np.column_stack(
        [
            proposal(a, d["cv"], d["z"]),
            d["z"][:, 1],
            z[:, 1],
            net[:, 1],
            alt[:, 1],
            a["post"][:, 1],
            t + dt,
        ]
    )
    shifts = (dates - t[:, None]).clip(-1, 1)
    # Separar la evidencia de cruce y el ritmo observado alrededor del reloj antiguo.
    clock = np.column_stack(
        [
            t,
            t * t,
            a["late"],
            shifts,
            abs(shifts),
            np.tanh((t[:, None] - 6) * 1.2) * shifts,
            a["tree"][:, 0],
            a["shift238"],
            a["trust"],
            a["width"],
            a["low"],
            net[:, 3:11],
            risk,
            q[:, 2:4],
            expit(alt[:, 0]),
            alt[:, 2],
            alt[:, 6],
            opt,
            c[:, 2:5],
            a["rg"][:, 5],
        ]
    )
    traces = np.stack((signal, mean, sigma, prob), axis=2)
    axis = 0.5 + np.arange(38) * 0.25
    detail = []
    for off in [-2, -1, 0, 1, 1.5]:
        u = axis - (t[:, None] + off).clip(0.5, 9.75)
        weights = np.exp(-0.5 * (u / 0.44) ** 2)
        weights /= weights.sum(1)[:, None]
        value = np.einsum("ni,nij->nj", weights, traces)
        derivative = np.einsum("ni,nij->nj", weights * u, traces - value[:, None, :])
        detail.extend([value, derivative])
    x = np.column_stack([clock, *detail, traces[:, -6:].mean(1), traces[:, -6:].std(1)])
    if not np.isfinite(x).all():
        raise ValueError("Falta evidencia temporal")
    return x


def fit(a, x, train, pairs):
    y = a["target"]
    t = a["t"]
    use = train & np.isfinite(y) & (t > 4) & (a["late"] > 0.45)
    # Un ajuste sobre todos los candidatos y otro restringido a señal suficiente.
    reliable = use & (a["avg"] > 0.65) & (a["prior"] > 0)
    return {
        f"{j}_{k}": v
        for j, (take, penalty) in enumerate([(use, 0.70), (reliable, 1.2)])
        for k, v in enumerate(paired_fit(x, y, t, take, pairs, penalty, 0.6))
    }


def predict(x, model):
    return np.column_stack(
        [transform(x, [model[f"{j}_{k}"] for k in range(3)]) for j in range(2)]
    )


def calibrate(a, x, pairs):
    shift = np.zeros((len(x), 2))
    for k in np.unique(a["g"]):
        take = a["g"] == k
        shift[take] = predict(x[take], fit(a, x, ~take, pairs))
    return shift


def dates(a, d, z, dt, net, shift):
    t = a["t"]
    regional = a["proposed"]
    # El reloj de las altas tiene margen para corregir más que en las cifras confirmadas.
    center = t + shift[:, 0]
    ensemble = t + np.mean(shift, axis=1)
    summary = proposal(a, d["cv"], d["z"])
    direct = t + dt
    voter = np.median(
        np.column_stack([summary, z[:, 1], direct, net[:, 1], ensemble]), axis=1
    )
    old = np.column_stack(
        [t, regional, 0.75 * regional + 0.25 * ensemble, 0.75 * regional + 0.25 * voter]
    )
    more = np.column_stack(
        [
            center,
            ensemble,
            voter,
            (2 * direct + summary) / 3,
            0.50 * ensemble + 0.25 * direct + 0.25 * net[:, 1],
        ]
    )
    return old.clip(0.25, 9.9), more.clip(0.25, 9.9)
