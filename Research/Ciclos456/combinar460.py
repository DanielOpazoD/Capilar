"""Integrar las observaciones sin introducir otras copias del mismo episodio."""

import json
import numpy as np
from datos458 import WORK, OLD


def join(rows, x):
    import inferir458

    for r, p in zip(rows, inferir458.predict(x), strict=True):
        r["gpu"] = p
    return rows


def historical():
    # 454 se usó para aprender la pérdida de contraste y se excluye de esta comparación.
    rows = [r for r in json.loads((OLD / "dev.json").read_text()) if r["bank"] != "454"]
    parts = []
    for bank in ["436R", "442", "444"]:
        for tag in (["desarrollo"] if bank == "444" else []) + ["examen", "replica"]:
            path = OLD.parent / "ciclos444" / (bank + tag)
            keys = [
                r["key"]
                for r in json.loads(
                    (path.parent / (path.name + "_score.json")).read_text()
                )
            ]
            a = np.load(path.with_suffix(".npy"))
            idx = sum(len(x) for x in parts)
            assert keys == [r["key"] for r in rows[idx : idx + len(a)]]
            parts.append(a)
    return join(rows, np.concatenate(parts))


def run(tag, track=True):
    from inferir452 import predict
    from politica453 import reader

    f = WORK / ("460" + tag)
    rows = json.loads(f.with_suffix(".json").read_text())
    x = np.load(f.with_suffix(".npy"))
    quality = json.loads((WORK / f"optica460{tag}.json").read_text())
    tracking = (
        json.loads((WORK / f"rastreo460{tag}.json").read_text()) if track else None
    )
    for r, v in zip(rows, predict(x), strict=True):
        r["bank"] = "460"
        r["tag"] = tag
        r["new"] = v
        r["opt"] = quality[r["key"]]
        r["454"] = reader(r)[0]
        r["track"] = tracking[r["key"]] if tracking else None
    from reloj460 import apply

    for r, s in zip(rows, apply(x), strict=True):
        r["shape"] = s
    return join(rows, x)


if __name__ == "__main__":
    from evaluar442 import worker_init

    worker_init()
    rows = historical() + run("desarrollo")
    (WORK / "dev.json").write_text(json.dumps(rows, allow_nan=False))
    print(len(rows))
