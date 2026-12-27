"""La confirmación filtra el orden de preferencia de 642 sin volver a optimizarlo."""

import json

from banco637 import CAMERAS, CONFIRM, WORK
from ensayo642 import read_signals
from evaluar642 import BASE, evaluate, save


def preferred(d):
    scores = d["balance"]
    return sorted(
        (m for m in scores if d["elegibles"][m] and scores[m] > scores[BASE] + 1e-12),
        key=lambda m: (-scores[m], d["cambioErrorComun"][m] or 0.0),
    )


def replicate(first, second):
    order = preferred(first)
    if first["lector"] != (order + [BASE])[0]:
        raise ValueError("El orden no reproduce la selección de 642")
    confirm = set(preferred(second))
    if set(second["balance"]) != {BASE, *order}:
        raise ValueError("Faltan candidatos o se reincorporó uno vetado")
    eligible = [m for m in order if m in confirm]
    return {
        "orden642": order,
        "elegido642": first["lector"],
        "superanAmbos": eligible,
        "lector": (eligible + [BASE])[0],
    }


def run():
    first = json.loads((WORK / "Decision642.json").read_bytes())
    names = [BASE, *preferred(first)]
    cases = {}
    for p in CONFIRM:
        trials = cases[p] = {}
        for c in CAMERAS:
            obs, scores = read_signals(p + c)
            trials[c] = (obs, {k: scores[k] for k in names})
            print(p, c, flush=True)
    results = evaluate(cases)
    adopted = replicate(first, results["decision"])
    results["adopcion"] = adopted
    save(cases, results, WORK, cycle=643)
    (WORK / "Adopcion643.json").write_text(
        json.dumps(adopted, indent=2, allow_nan=False) + "\n"
    )
    print(adopted)


if __name__ == "__main__":
    run()
