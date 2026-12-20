"""Comprobar que existe un cruce antes de reutilizar el tiempo de otra regla."""

import numpy as np


def evidence(u):
    final = u["curve"][:, -1]
    tail = u["curve"][:, -3:].mean(1)
    # Sin usar etiquetas ni el instante verdadero de cruce.
    return 0.7 * final + 0.3 * tail


def veto(origin, anchor, proposal, u):
    inherited = np.array([bool(x and y) for x, y in zip(origin, anchor)])
    candidate = np.array([bool(t) for t in proposal])
    supported = evidence(u)
    # Un desacuerdo de admisión necesita corroboración, aunque el 85 dé fecha.
    # Ante acuerdo se retira solo si el rechazo de la red es muy fuerte.
    return candidate & (supported < np.where(inherited, 0.10, 0.50))
