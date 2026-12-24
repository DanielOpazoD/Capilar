"""Unificar los lectores por toma. Los pares y etiquetas solo se usan para evaluar."""

import json
import numpy as np
from datos464 import WORK, OLD, HERE


def run(tag, number="466", use_network=True):
    from politica460 import reader
    from revision460 import safeguard

    centers = json.loads((WORK / f"centro{number}{tag}.json").read_text())
    x = np.load((WORK if number == "466" else OLD) / f"{number}{tag}.npy")
    if number == "466":
        from inferir452 import predict
        from politica453 import reader as previous
        from reloj460 import apply
        from combinar460 import join

        rows = json.loads((WORK / f"466{tag}.json").read_text())
        optical = json.loads((WORK / f"optica466{tag}.json").read_text())
        for r, s, p in zip(rows, apply(x), predict(x), strict=True):
            r.update(shape=s, new=p, tag=tag, opt=optical[r["key"]])
            r["454"] = previous(r)[0]
        join(rows, x)
    elif number == "460":
        if tag == "desarrollo":
            rows = [
                r
                for r in json.loads((OLD / "dev.json").read_text())
                if r["bank"] == "460"
            ]
        else:
            filename = "Extra460.jsonl" if tag == "extra" else "Evaluacion460.jsonl"
            rows = [
                json.loads(line)
                for line in (HERE.parent / "Ciclos456" / filename)
                .read_text()
                .splitlines()
                if json.loads(line)["tag"] == tag
            ]
        assert [r["key"] for r in rows] == [
            r["key"] for r in json.loads((OLD / f"460{tag}.json").read_text())
        ]
    else:
        raise ValueError(number)
    assert {r["key"] for r in rows} == centers.keys()
    for r in rows:
        r["center"] = centers[r["key"]]
        r["track"] = r["center"]["track"]
        r["bank"] = number
        r["460"] = reader(r)[0]
        r["460R"] = safeguard(r["460"], r["454"], r["gpu"]["error"])
    if use_network:
        import inferir464

        for r, net in zip(rows, inferir464.predict(x), strict=True):
            r["deep"] = net
    return rows


if __name__ == "__main__":
    from evaluar442 import worker_init

    worker_init()
    dev = run("desarrollo", "460") + run("extra", "460") + run("desarrollo")
    assert len(dev) == 288 and len(set(r["seed"] for r in dev)) == 32
    assert not set(r["seed"] for r in dev).intersection(
        json.loads((HERE / "nube/matrices.json").read_text())["seeds460"]
    )
    (WORK / "dev.json").write_text(json.dumps(dev, allow_nan=False))
