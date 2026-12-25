"""Auditoría posterior, sin modificar los umbrales del examen ni de la réplica."""

import json
import numpy as np
from rutas538 import HERE
from decision538 import decide
from diagnostico538 import pack
from lector538 import limits
from optica538 import WINDOWS


def examine():
    with np.load(HERE / "Replica538.npz") as f:
        x = f["x"]
        m = json.loads(str(f["meta"]))
    records = []
    for k, mat in zip(WINDOWS, pack(x, m)):
        for i, (v, r) in enumerate(zip(mat, m)):
            out = decide(v, limits())
            if out["sensible"] and not r["T"]:
                records.append(
                    dict(
                        index=i,
                        window=k,
                        strict=out["538"],
                        sensitive=out["sensible"],
                        score=out["score"],
                        seed=r["seed"],
                        case=r["case"],
                        limit=r["limit"],
                        crf=r["crf"],
                        target=r["target"],
                        center=r["center"],
                        fingers=r["fingers"],
                        motion=r["motion"],
                        light=r["light"],
                        onsetError=r["onset"] - r["pre"],
                        quality=v[8],
                        support=v[9],
                        fit=v[0],
                        forest=v[66],
                        network=out["red"],
                        oppositeScore=decide(mat[i - 3], limits())["score"]
                        if r["case"] == "detenida"
                        else None,
                    )
                )
    (HERE / "Errores538.json").write_text(
        json.dumps(records, indent=2, default=float) + "\n"
    )
    for r in records:
        print(
            r["index"],
            r["window"],
            r["strict"],
            r["case"],
            r["limit"],
            r["crf"],
            r["seed"],
        )


if __name__ == "__main__":
    examine()
