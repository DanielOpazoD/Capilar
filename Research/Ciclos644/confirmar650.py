"""La confirmación filtra el orden de preferencia de 649 sin volver a optimizarlo."""

import json

from banco644 import CAMERAS, CONFIRM, WORK
from ensayo649 import read_signals
from evaluar649 import BASE, evaluate, rank, save


def replicate(first, second, stage=649):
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


def run(stage=649):
    confirmation = CONFIRM
    if stage == 651:
        from banco651 import CONFIRM as confirmation
    cycle = stage + 1
    first = json.loads((WORK / f"Decision{stage}.json").read_bytes())
    names = [BASE, *rank(first)]
    cases = {}
    for p in confirmation:
        trials = cases[p] = {}
        for c in CAMERAS:
            obs, scores = read_signals(p + c)
            trials[c] = (obs, {k: scores[k] for k in names})
            print(p, c, flush=True)
    results = evaluate(cases)
    adopted = replicate(first, results["decision"], stage)
    results["adopcion"] = adopted
    save(cases, results, WORK, cycle=cycle)
    (WORK / f"Adopcion{cycle}.json").write_text(
        json.dumps(adopted, indent=2, allow_nan=False) + "\n"
    )
    print(adopted)


if __name__ == "__main__":
    run()
