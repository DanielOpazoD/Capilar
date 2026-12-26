"""Confirmación adicional, solo 629 y el ganador de las dos réplicas."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import banco630 as bank

SPLIT = "h635"
FIRST = 9300000
COUNT = 1536
WINNER = "633A"


def register():
    for b, (first, n) in bank.SPLITS.items():
        if b != SPLIT and max(FIRST, first) < min(FIRST + COUNT, first + n):
            raise ValueError("Solapamiento con un banco previo")
    bank.SPLITS[SPLIT] = FIRST, COUNT
    for light in bank.CAMERAS:
        bank.PLAN[SPLIT + light] = FIRST, COUNT, "mixto"


def run_reference(light):
    register()
    bank.reference(SPLIT + light)


def run(check_only=False):
    import torch

    import decision633
    from evaluar630 import evaluate, save
    from inferir631 import cached, infer

    torch.set_num_threads(3)
    register()
    if not check_only:
        bank.generate(SPLIT)
    rows = bank.verify(SPLIT)
    if not check_only:
        with ProcessPoolExecutor(3) as pool:
            list(pool.map(run_reference, bank.CAMERAS))
    cases = {SPLIT: {}}
    for light in bank.CAMERAS:
        b = SPLIT + light
        if not check_only:
            infer(b)
        a, f, g = cached(b)
        predictions = {k: decision633.read(a, f, g, k) for k in ("629", WINNER)}
        np.testing.assert_allclose(
            predictions["629"], np.load(bank.WORK / (b + "_629.npy")), atol=2e-6
        )
        cases[SPLIT][light] = rows, predictions
    report = evaluate(cases)
    save(cases, report, bank.WORK, cycle="Confirmacion635")
    print(json.dumps(report["decision"], ensure_ascii=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--solo-revisar", action="store_true")
    run(cli.parse_args().solo_revisar)
