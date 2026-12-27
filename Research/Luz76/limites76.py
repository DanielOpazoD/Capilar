"""Diagnóstico posterior a la última prueba. Nunca cambia el lector ni usa la reserva clínica."""

from collections import Counter

import numpy as np
from capas66 import save

from bancos76 import HERE
from evaluar_b76 import GROUP, MAIN, additional
from politica76 import gates
from politica_b76 import verify


def audit(rows):
    observed = [r for r in rows if r["z"]]
    hidden = [r for r in rows if not r["z"]]
    rejected = [r for r in rows if not r["new"]]
    available = [r for r in observed if not r["new"]]

    def blockers(r):
        return gates(*(r[k] for k in ("q", "x", "d", "judge", "z", "route")))

    all_gates = [blockers(r) for r in available]
    signal = Counter()
    for r in available:
        q, d = r["q"], r["d"]
        if q["snr"] < 5:
            signal["snr"] += 1
        if q["initial"] < 10:
            signal["initial"] += 1
        if q["legacy"] < 1.4:
            signal["legacy"] += 1
        if d["optics"]["initial"] < 14:
            signal["optical"] += 1

    def clocks(items):
        err = np.array([r["route"]["t"] - r["T"] for r in items])

        def hit(r):
            return min(abs(v - r["T"]) for v in r["z"]["clock"]) < 0.5

        return dict(
            n=len(items),
            anyHit=sum(hit(r) for r in items),
            routeHit=int((abs(err) < 0.5).sum()),
            meanError=float(err.mean()),
            mae=float(abs(err).mean()),
            median=float(np.median(err)),
            meanClock=float(np.mean([r["route"]["t"] for r in items])),
        )

    return dict(
        n=len(rows),
        noSignal=len(hidden),
        missingTrack=sum(not r["q"] for r in hidden),
        measured=len(rows) - len(rejected),
        profiles=clocks(observed),
        unconfirmed=clocks(available),
        first=dict(Counter(r["why"] for r in rejected)),
        allFailed=dict(Counter(k for tests in all_gates for k in tests)),
        sole=dict(Counter(t[0] for t in all_gates if len(t) == 1)),
        multiple=sum(len(t) > 1 for t in all_gates),
        contrast=dict(signal),
    )


def main():
    verify()
    cases = [r for name in (*MAIN, GROUP) for r in additional(name) if r["T"]]
    assert len(cases) == 880
    result = {"all": audit(cases)}
    for a, b in ((0, 3), (3, 6), (6, 8), (8, 10)):
        result[f"{a}-{b}"] = audit([r for r in cases if a <= r["T"] < b])
    save(HERE / "Limites.json", result)
    for k, v in result.items():
        print(k, v["noSignal"], v["profiles"], v["sole"])


if __name__ == "__main__":
    main()
