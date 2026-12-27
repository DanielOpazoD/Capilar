"""El tiempo se estima aparte. Si el cruce es dudoso nunca se publica un pronóstico."""

import numpy as np
from regla250 import allowed, measures, times


def margins(a, c, z, clock, center):
    s = measures(a)
    # Evidencia contra una detención. Reducir la confianza si una red disiente.
    safe = np.minimum(s[:, 0], s[:, 1] + 0.35)
    vote = z[:, 4] - 0.5 * z[:, 5] - 0.25 * z[:, 6]
    # El signo debe sobrevivir a quitar cualquiera de los cuatro últimos segundos.
    robust = np.minimum(c[:, 0], c[:, 3] / c[:, 1].clip(0.25))
    timing = np.minimum(s[:, 3], (clock[:, 1] - 0.5) * 4 + 0.6)
    agreement = abs(center + clock[:, 0] - a["t"])
    return np.column_stack([safe, vote, robust, timing, agreement])


def candidate(a, c, z, clock, center, q, param, relax=0):
    risk, confidence, light, quality, gap, agreement = param
    return (
        allowed(a, measures(a), relax)
        & (a["late"] > 0.80 - relax * 0.25)
        & (q[:, 0] > risk - relax)
        & (q[:, 1] > confidence - 0.25 * relax)
        & (q[:, 2] > -relax)
        & (q[:, 3] > quality - relax)
        & (q[:, 4] < agreement + 0.25 * relax)
        & (c[:, 1] > gap - 0.5 * relax)
        & (a["rg"][:, 5] > light - relax)
        & (a["optical"][:, 6] >= 0.50 - relax * 0.5)
        & (a["optical"][:, 5] > -relax)
        & (z[:, 10] < 0.75 + 0.4 * relax)
        & (z[:, 6] < 0.2 + 0.1 * relax)
        & (np.minimum(z[:, 7], a["ready"]) > 0.5 - 0.25 * relax)
    )


def clocks(a, z, clock, center):
    old, new = times(a)
    t = a["t"]
    other = center + clock[:, 0] - t
    vote = z[:, 1] - t
    consensus = np.stack(
        [a["tree"][:, 0], a["shift238"], a["cv"][:, 5], other, vote], 1
    )
    common = np.column_stack(
        [
            np.zeros(len(t)),
            old[:, 3] * 0.20,
            np.median(consensus, axis=1).clip(-0.12, 0.12),
            (0.5 * (a["tree"][:, 0] + other)).clip(-0.12, 0.12),
            other.clip(-0.12, 0.12),
        ]
    )
    extra = np.column_stack(
        [
            new[:, 4],
            new[:, 2],
            np.median(consensus, axis=1),
            0.5 * (other + a["tree"][:, 0]),
            vote * 0.5,
            np.zeros(len(t)),
        ]
    ).clip(-0.28, 0.28)
    return common, extra


def decide(a, c, z, clock, center, rule):
    q = margins(a, c, z, clock, center)
    more = candidate(a, c, z, clock, center, q, rule["thresholds"])
    old, new = clocks(a, z, clock, center)
    correction = np.where(
        more,
        new[:, rule["extra"]],
        old[:, rule["common"]] * rule["weight"] * (a["late"] > 0.8),
    )
    return a["admitted"] | more, (a["t"] + correction).clip(0.25, 9.9), more, q
