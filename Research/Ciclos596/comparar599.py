"""Reejecución de 582 y 594 sobre idénticas tomas. Los brazos del alumno no se consultan aquí."""

import json
import os
import sys

import inferir577
import inferir591
import numpy as np
import torch
from comparar590 import baseline
from decision593 import RULE, candidate, decisions
from verificar582 import predict as metal

from banco596 import WORK


def previous(x, raw):
    c582, when = baseline(raw[:, :81], raw)
    # 594 ignora el auxiliar. Las entradas 20–23 se dejan expresamente a cero.
    obs = np.zeros((len(x), 101, 24), "f")
    obs[:, :, :20] = x[:, :, :20]
    p = np.zeros((len(x), 4, 4, 13))
    for k in range(3):
        p[:, k] = inferir591.predict(obs, k)
    c = candidate(obs, p)
    c594 = decisions(c, c582, json.loads(RULE.read_text())["corte"])["union"]
    return {"c582": c582, "c594": c594, "conf582": when}


if __name__ == "__main__":
    if os.environ.get("CAPILAR_591") == "mps":
        inferir577.predict = metal
        torch.set_num_threads(1)
    for k in sys.argv[1:]:
        with np.load(WORK / f"{k}.npz") as f:
            result = previous(f["x"], f["prior"])
        np.savez(WORK / f"{k}_previo.npz", **result)
        print(k, len(result["c582"]), flush=True)
