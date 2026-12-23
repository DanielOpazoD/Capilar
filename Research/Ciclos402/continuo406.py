"""Mediana temporal antes de condicionar por lado o decidir si contestar."""

import json
from concurrent.futures import ProcessPoolExecutor

from desafio406 import HERE, ROOT, SEEDS, TIMES
from evaluar406 import worker_init


def measure(job):
    from optica342 import capture
    from preparar355 import combine, raw
    from red367 import input_data
    from tejido343 import observation

    from datos402 import expand, observations
    from inferir402 import predict
    from lector406 import digest

    t, r = job
    path = ROOT / str(t) / "clips" / (r["key"] + ".mp4")
    assert digest(path) == r["sha"]
    z = combine([raw(observation(**capture(path)))])
    inp = {
        k: input_data(z, d) for k, d in [("std", 0), ("minus", -0.65), ("plus", 0.65)]
    }
    model = predict(expand(observations(z, inp), z))[0]["conjunto"]
    return {k: model[k] for k in ["median", "p8", "Plong", "nearLate", "event"]} | {
        "key": r["key"],
        "T": t,
        "sha": r["sha"],
    }


if __name__ == "__main__":
    from lector406 import verify

    verify()
    jobs = [
        (t, r)
        for seed in SEEDS
        for t in TIMES
        for r in json.loads((ROOT / str(t) / f"meta/{seed}.json").read_text())
        if r["case"] == "llega"
    ]
    assert len(jobs) == 144
    with ProcessPoolExecutor(4, initializer=worker_init) as pool:
        results = list(pool.map(measure, jobs))
    (HERE / "Continuo406.json").write_text(
        json.dumps(results, allow_nan=False, indent=2) + "\n"
    )
