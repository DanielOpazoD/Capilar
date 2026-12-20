"""Localizar la pérdida de diferencias tempranas en los pares indistinguibles a T90 + 0,5 s."""

import json
from pathlib import Path
import generar126 as g
from gemelos126 import twin


def main():
    if not __debug__:
        raise ValueError("Ejecutar sin -O")
    g.init()
    reports = g.base.read(g.ROOT / "intervencion.json")["details"]
    data = []
    for report in reports:
        seed = report["seed"]
        rows = g.base.read(g.FOLDER / f"{seed}.json")
        for i, k in enumerate(report["firstDifference"]["perfusion"]):
            p, q = rows[2*i:2*i+2]
            t90 = p["start"] + p["T"]
            if k / 30 <= t90 + 0.5:
                continue
            pair = dict(seed=seed, slots=[2*i, 2*i+1], shaPair=[p["sha"], q["sha"]])
            sample = twin(pair)
            first = sample["rawFirstDifference"]
            assert first is not None and first <= k
            assert k < sample["frames"]
            result = dict(
                seed=seed, arm=p["arm90"], crf=sample["crf"],
                rawFirstFrame=first, decodedFirstFrame=k,
                rawFirstMinusT90=first / 30 - t90,
                decodedFirstMinusT90=k / 30 - t90,
                delaySeconds=(k - first) / 30,
                bothVideoHashesReproduced=True,
            )
            print(result, flush=True)
            data.append(result)
    Path(__file__).with_name("Repeticion.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
