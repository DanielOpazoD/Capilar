"""Contrastes secundarios prefijados. Ninguna variante puede sustituir al candidato."""

import numpy as np
from motor129 import run
from bancos126 import ROOT, read


def variants(a, p, u, w, previous, proposal, events, z, policy):
    no = [None] * len(a.start)
    pure = run(no, no, a.start, p, u, w, policy)[0]
    control = run(
        a.origin, a.anchor, a.start, p, u, None, read(ROOT / "r127/Testigo.json")
    )[0]
    v = np.clip(z[policy["clock"]], 0.5, 9.75)

    def swap(e, t):
        return dict(e, t90=float(min(e["at"] - e["onset"], max(0.5, t)))) if e else None

    return [
        dict(
            oldNew=swap(old, v[i]),
            newOld=swap(new, old["t90"] if old else proposal[i]),
            noVotes=pure[i],
            no128=control[i],
            potential=float(v[i]),
            potentialOld=float(old["t90"] if old else proposal[i]),
        )
        for i, (old, new) in enumerate(zip(previous, events))
    ]
