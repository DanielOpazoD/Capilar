"""Usar máximos de errores observados por banda, sin atribuir garantías poblacionales."""

import json
import numpy as np
from rutas538 import HERE, WORK
from optica538 import WINDOWS, endpoint
from decision538 import describe, decide
from metricas538 import report


def main():
    with np.load(WORK / "dev.npz") as z:
        meta = json.loads(str(z["meta"]))
        data = z["a"]
    risk = [[], [], []]
    for k, mat in zip(WINDOWS, data):
        for r, v in zip(meta, mat):
            ok, s, t, reason, b = describe(v)
            if ok and (not r["T"] or r["T"] > endpoint(r, k)):
                risk[b].append(s)
    cuts = [round(max(0.575, max(pool, default=0)) + 0.012, 5) for pool in risk]
    card = {
        "cuts": cuts,
        "maximum": [max(pool, default=None) for pool in risk],
        "n": [len(pool) for pool in risk],
    }
    print(card)
    for k, mat in zip(WINDOWS, data):
        out = [decide(v, cuts) for v in mat]
        card[str(k)] = report(meta, k, out)
        print(k, card[str(k)]["538"])
    (HERE / "Desarrollo538.json").write_text(json.dumps(card, indent=2) + "\n")


if __name__ == "__main__":
    main()
