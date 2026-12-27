"""Exportar las señales de examen, sin dar la respuesta al predictor."""

import json
import numpy as np
from grupos544 import TEST, WORK, GROUPS, TRAIN, DEV
from rutas544 import HERE
from datos543 import read_groups


def make():
    test = set(s for g in TEST for s in GROUPS[g])
    dev = set(s for g in TRAIN + DEV + ["val", "r1", "r2"] for s in GROUPS[g])
    assert len(test) == 96 and test.isdisjoint(dev)
    x, m, g = read_groups(TEST)
    with np.load(WORK / "baseline.npz") as base:
        old = json.loads(str(base["meta"]))
        assert len(m) == len(old) == 864
        assert [r["key"] for r in old] == [r["key"] for r in m]
        assert len(set(r["key"] for r in m)) == 864
        assert all(
            (a["post"], a["pre"]) == (b["post"], b["pre"]) for a, b in zip(m, old)
        )
        np.savez_compressed(
            HERE / "Examen544.npz",
            x=x,
            meta=json.dumps(m),
            audit=g,
            prior=base["pred"],
            geo=base["audit"],
            prev=base["meta"],
            t=base["t"],
        )


if __name__ == "__main__":
    make()
