"""Un archivo por predicción. Los pares experimentales no se usan para inferir."""

import json
from datos452 import PREV, WORK
import numpy as np


def scores(bank, tag):
    from inferir452 import predict
    from politica448 import reader

    path = (WORK if bank == "454" else PREV) / (bank + tag)
    rows = json.loads(
        (
            path.parent / (path.name + (".json" if bank == "454" else "_score.json"))
        ).read_text()
    )
    obs = np.load(path.with_suffix(".npy"))
    quality = json.loads((WORK / f"optica{bank}.json").read_text())
    for r, s in zip(rows, predict(obs), strict=True):
        r["448"] = reader(r)[0]
        r["opt"] = quality[r["key"]]
        r["new"] = s
        r["bank"] = bank
    return rows


def development():
    return [
        r
        for bank in ("436R", "442", "444", "454")
        for tag in (
            ["desarrollo"]
            if bank == "454"
            else (
                ["desarrollo", "examen", "replica"]
                if bank == "444"
                else ["examen", "replica"]
            )
        )
        for r in scores(bank, tag)
    ]


if __name__ == "__main__":
    from evaluar442 import worker_init

    worker_init()
    rows = development()
    (WORK / "dev.json").write_text(json.dumps(rows, allow_nan=False))
    print(len(rows))
