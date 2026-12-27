"""Comprobación exploratoria posterior. Tres velocidades en cada escena nueva."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import banco406 as bank

ROOT = bank.ROOT.parent / "desafio"
SEEDS = range(30703001, 30703007)
TIMES = (6.5, 7.5, 8.5)
HERE = Path(__file__).resolve().parent


def generate(seed):
    bank.GROUPS = {"examen": SEEDS}
    design = bank.design
    for t in TIMES:
        bank.ROOT = ROOT / str(t)
        for d in ["meta", "clips"]:
            (bank.ROOT / d).mkdir(exist_ok=True, parents=True)
        bank.renderer()
        tag, _, limit, amp, arm = design(seed)
        with patch.object(bank, "design", return_value=(tag, t, limit, amp, arm)):
            bank.make(seed)
    return seed


def read_one(job):
    import motor406
    from lector406 import analyze, digest

    t, r = job
    path = ROOT / str(t) / "clips" / (r["key"] + ".mp4")
    assert digest(path) == r["sha"]
    line = {
        k: r[k]
        for k in (
            "seed",
            "T",
            "family",
            "light",
            "motion",
            "crf",
            "key",
            "sha",
            "start",
        )
    }
    evaluate = motor406.evaluate

    def observe(*args):
        result = evaluate(*args)
        out, why, _, audit = result
        for k in ("anterior", "referencia", "final"):
            line[k] = out[k]
        line.update(
            reason=why,
            clock=audit["clock"],
            pshort=audit["Pshort"],
            plong=audit["Plong"],
        )
        return result

    with patch.object(motor406, "evaluate", observe):
        result, _ = analyze(path)
    assert result == line["final"]
    return line


def run():
    from evaluar406 import worker_init

    jobs = []
    for seed in SEEDS:
        null = []
        for t in TIMES:
            rr = json.loads((ROOT / str(t) / f"meta/{seed}.json").read_text())
            null.append([r["feed"] for r in rr if r["case"] == "nula"])
            jobs.extend((t, r) for r in rr if r["case"] == "llega")
        assert null[0] == null[1] == null[2] and len(null[0]) == 4
    assert len(jobs) == 144
    with ProcessPoolExecutor(8, initializer=worker_init) as pool:
        results = []
        for i, line in enumerate(pool.map(read_one, jobs)):
            results.append(line)
            if i % 16 == 15:
                print(i + 1, flush=True)
    (HERE / "Desafio406.json").write_text(
        json.dumps(results, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    if sys.argv[1] == "render":
        with ProcessPoolExecutor(6) as pool:
            for k in pool.map(generate, SEEDS):
                print(k, flush=True)
    else:
        run()
