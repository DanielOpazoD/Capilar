"""Reproducir la política de 394 en el material abierto y comprobar la paridad."""

import csv
import json

import banco390
import torch
from motor394 import evaluate, neural, policy

from datos396 import HERE, U, Z


def reduce_item(out, a):
    keys = ("base", "principal", "revisada", "anterior", "previa", "ultima", "final")
    return {
        "out": {k: out[k] for k in keys},
        "prior": {
            k: v for k, v in a["conjunto"].items() if k not in ("trace", "d", "density")
        },
    }


def main():
    torch.set_num_threads(1)
    rows = json.loads((U / "previos.json").read_text())
    prev = json.loads((Z / "previas.json").read_text())
    result = []
    with (Z / "dev.jsonl").open() as f:
        for r, w, line in zip(rows[:7784], prev, f, strict=True):
            a = json.loads(line)
            out, _ = policy(w["old"], r["m"], r["p"], r["e"], r["f"], a)
            result.append(reduce_item(out, a))
    hist = list(csv.DictReader((HERE.parent / "Ciclos390/Evaluacion394.csv").open()))
    for tag in banco390.GROUPS:
        z = banco390.profiles(tag)
        inp = banco390.inputs(tag)
        for b, u, a in zip(*neural(z, inp), strict=True):
            i = len(result)
            r = rows[i]
            ref = hist[i - 7784]
            out, _, _ = evaluate(r["old"], r["m"], r["p"], r["e"], r["f"], b, u, a)
            item = reduce_item(out, a)
            assert r["key"] == ref["key"] and r["sha"] == ref["sha"]
            for k, v in item["out"].items():
                assert bool(v) == bool(ref[k + "_side"])
                if v:
                    assert (
                        v["side"] == int(ref[k + "_side"])
                        and abs((v["t"] or 0) - float(ref[k + "_t"] or 0)) < 1e-4
                    )
            result.append(item)
    assert len(result) == 8744
    (U / "previas.json").write_text(json.dumps(result, allow_nan=False))
    print("Paridad 394", len(hist))


if __name__ == "__main__":
    main()
