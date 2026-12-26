"""Confirmación prospectiva en dos réplicas adicionales. Sin entrenamiento."""

import json

import numpy as np

from banco630 import CAMERAS, WORK
from banco636 import FRESH, register
from decision636 import candidates
from evaluar630 import evaluate, save
from inferir631 import cached


def run():
    register()
    cases = {}
    for p in FRESH:
        cases[p] = {}
        for k in CAMERAS:
            name = p + k
            rows = json.loads((WORK / f"{name}.json").read_bytes())
            readings = candidates(*cached(name))
            np.testing.assert_allclose(
                np.load(WORK / f"{name}_629.npy"), readings["629"], atol=2e-6
            )
            if (np.isfinite(readings["636T"]) & np.isnan(readings["629"])).any():
                raise ValueError("Una corrección agregó mediciones")
            cases[p][k] = rows, readings
    report = evaluate(cases)
    save(cases, report, WORK, cycle=636)
    print(json.dumps(report["decision"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run()
