"""La confirmación filtra el orden de preferencia de 658 sin volver a optimizarlo."""

import json

from banco653 import CAMERAS, CONFIRM, WORK
from ensayo658 import batch
from evaluar658 import BASE, evaluate, rank, save


def replicate(first, second, stage=658):
    order = rank(first)
    if first["lector"] != (order + [BASE])[0]:
        raise ValueError("El orden no reproduce la selección")
    confirm = set(rank(second))
    if set(second["balance"]) != {BASE, *order}:
        raise ValueError("Faltan candidatos o se reincorporó uno vetado")
    eligible = [m for m in order if m in confirm]
    return {
        f"orden{stage}": order,
        f"elegido{stage}": first["lector"],
        "superanAmbos": eligible,
        "lector": (eligible + [BASE])[0],
    }


def run():
    stage = 658
    confirmation = CONFIRM
    cycle = stage + 1
    first = json.loads((WORK / f"Decision{stage}.json").read_bytes())
    names = [BASE, *rank(first)]
    cases = batch(confirmation)
    for p in confirmation:
        trials = cases[p]
        for c in CAMERAS:
            obs, scores = trials[c]
            trials[c] = (obs, {k: scores[k] for k in names})
            print(p, c, flush=True)
    results = evaluate(cases)
    adopted = replicate(first, results["decision"], stage)
    adopted["actual"] = adopted["lector"]
    results["adopcion"] = adopted
    save(cases, results, WORK, cycle=cycle)
    (WORK / f"Adopcion{cycle}.json").write_text(
        json.dumps(adopted, indent=2, allow_nan=False) + "\n"
    )
    print(adopted)


if __name__ == "__main__":
    run()
