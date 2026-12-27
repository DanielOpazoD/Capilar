"""La confirmación filtra el orden de preferencia de 649 sin volver a optimizarlo."""

import json

from banco644 import CAMERAS, CONFIRM, WORK
from ensayo649 import read_signals
from evaluar649 import BASE, evaluate, rank, save


def replicate(first, second):
    order = rank(first)
    if first["lector"] != (order + [BASE])[0]:
        raise ValueError("El orden no reproduce la selección de 649")
    confirm = set(rank(second))
    if set(second["balance"]) != {BASE, *order}:
        raise ValueError("Faltan candidatos o se reincorporó uno vetado")
    eligible = [m for m in order if m in confirm]
    return {
        "orden649": order,
        "elegido649": first["lector"],
        "superanAmbos": eligible,
        "lector": (eligible + [BASE])[0],
    }


def run():
    first = json.loads((WORK / "Decision649.json").read_bytes())
    names = [BASE, *rank(first)]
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
    save(cases, results, WORK, cycle=650)
    (WORK / "Adopcion650.json").write_text(
        json.dumps(adopted, indent=2, allow_nan=False) + "\n"
    )
    print(adopted)


if __name__ == "__main__":
    run()
