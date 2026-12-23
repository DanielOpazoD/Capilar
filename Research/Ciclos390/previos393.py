"""Reconstruir las decisiones históricas sin consultar el nuevo banco."""

import csv
import json

import numpy as np
import torch
from inferir379 import predict as earlier
from inferir387 import predict
from politica387 import evaluate

from datos393 import HERE, Y, Z


def main():
    torch.set_num_threads(1)
    rows = json.loads((Z / "previos.json").read_text())
    data = np.load(Z / "basic.npy")[6944:]
    p = json.loads((Y / "pred.json").read_text())
    b = json.loads((Y / "prior.json").read_text())
    p.extend(predict(data))
    b.extend(earlier(data))
    hist = list(csv.DictReader((HERE.parent / "Ciclos384/Evaluacion388.csv").open()))
    summary = []
    for i, (r, a, v) in enumerate(zip(rows, p, b, strict=True)):
        out = evaluate(r["old"], r["m"], r["p"], r["e"], r["f"], v, a)[0]
        if i >= 6944:
            ref = hist[i - 6944]
            assert ref["key"] == r["key"] and ref["sha"] == r["sha"]
            for key in ("anterior", "previa", "final"):
                current = out[key]
                assert bool(current) == bool(ref[key + "_side"])
                if current:
                    assert current["side"] == int(ref[key + "_side"])
                    assert abs((current["t"] or 0) - float(ref[key + "_t"] or 0)) < 1e-4
        summary.append(
            {
                "old": out,
                "last": {
                    k: v for k, v in a["conjunto"].items() if k not in ("d", "density")
                },
            }
        )
    (Z / "previas.json").write_text(json.dumps(summary, allow_nan=False))
    print("Paridad histórica", len(hist))


if __name__ == "__main__":
    main()
