"""Separar confirmación de cruce y suficiencia temporal en las propuestas omitidas."""

from rutas258 import ROOT, T, LAST, DEV, write
from datos259 import development
from evidencia182 import logistic, apply
from regla250 import measures
from proyeccion260 import profile
from scipy.special import expit
import numpy as np


def proposal(a, cv, z):
    # Corregir en las omitidas sin ajustar una constante por duración real.
    t = a["t"]
    signed = np.stack(
        [cv[:, 1], cv[:, 2], a["tree"][:, 0], z[:, 1] - t, a["shift238"]], 1
    )
    return t + np.median(signed, 1).clip(-0.32, 0.32)


def evidence(a, prior, z, cv, axis, regions):
    t = a["t"]
    # Consenso de fecha y evidencia de recuperación en la misma toma.
    dates = np.column_stack(
        [prior[:, 1], z[:, 1], z[:, 12:16], a["post"][:, 1], t[:, None] + cv]
    )
    delta = (dates - t[:, None]).clip(-1, 1)
    width = np.percentile(dates, 75, axis=1) - np.percentile(dates, 25, axis=1)
    gap = abs(cv[:, 3] - cv[:, 4])
    factors = measures(a)
    optical = np.column_stack([regions, axis, a["optical"], a["rg"], a["green"]])
    cross = np.column_stack(
        [
            optical,
            prior[:, 3:12],
            z[:, 3:12],
            a["avg"],
            a["ready"],
            a["width"],
            a["low"],
            a["sensitive"],
            a["stop"],
            t,
        ]
    )
    timing = np.column_stack(
        [
            cross,
            delta,
            abs(delta),
            gap,
            width,
            a["trust"],
            a["cv"][:, 3],
            a["tree"][:, 1:4],
            a["hit238"],
            factors[:, 3],
        ]
    )
    return dict(cross=cross, timing=timing, width=width, gap=gap)


def fit(features, a, when, mask):
    y = a["target"]
    pos = np.isfinite(y)
    hit = abs(y - when) < 0.5
    valid = mask & pos
    # El ajuste de aciertos entre los rechazados no reutiliza las admisiones fáciles.
    rejected = valid & ~a["admitted"] & (a["late"] > 0.50)
    return dict(
        cross=logistic(features["cross"][mask], pos[mask], 135),
        hit=logistic(features["timing"][valid], hit[valid], 160),
        missing=logistic(features["timing"][rejected], hit[rejected], 210),
    )


def infer(features, parameters):
    return np.column_stack(
        [
            apply(features["cross"], parameters["cross"]),
            apply(features["timing"], parameters["hit"]),
            apply(features["timing"], parameters["missing"]),
            features["width"],
            features["gap"],
        ]
    )


def load(pilot):
    a = development()
    d = dict(np.load(T / ("piloto.npz" if pilot else "fitted.npz")))
    d.update(
        axis=profile(np.load(T / "eje.npy"), a["t"]),
        prior=np.load(LAST / "gpu.npz")["z"],
    )
    return a, d


def train(pilot):
    a, d = load(pilot)
    feat = evidence(a, **d)
    when = proposal(a, d["cv"], d["z"])
    out = np.zeros((len(when), 5))
    for k in DEV:
        test = a["g"] == k
        trained = fit(feat, a, when, ~test)
        out[test] = infer({n: x[test] for n, x in feat.items()}, trained)
    if not pilot:
        write(ROOT / "Riesgo261.json", fit(feat, a, when, np.ones(len(when), bool)))
    np.save(T / ("riesgoP.npy" if pilot else "riesgo.npy"), out)
    print("Brier cruce", np.mean((expit(out[:, 0]) - np.isfinite(a["target"])) ** 2))


if __name__ == "__main__":
    import sys

    train("--piloto" in sys.argv)
