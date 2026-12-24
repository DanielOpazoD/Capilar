"""Unificar mediciones por película. Sin etiquetas en el lector ni copias hermanas."""

import json
import numpy as np
from datos470 import WORK, OLD, HERE, sample


def history(rows, x, tag):
    import inferir452, inferir464, politica453, politica460, reloj460
    from revision460 import safeguard
    from combinar460 import join

    optical = json.loads((WORK / f"optica472{tag}.json").read_text())
    join(rows, x)
    for r, new, shape, deep in zip(
        rows,
        inferir452.predict(x),
        reloj460.apply(x),
        inferir464.predict(x),
        strict=True,
    ):
        r.update(new=new, opt=optical[r["key"]], shape=shape, deep=deep, tag=tag)
        r["454"] = politica453.reader(r)[0]
        r["460"] = politica460.reader(r)[0]
        r["460R"] = safeguard(r["460"], r["454"], r["gpu"]["error"])


def run(tag, num=472, use_network=True):
    from politica465 import reader
    import relojes469

    m = json.loads((WORK / f"superficie{num}{tag}.json").read_text())
    if num == 466:
        if tag == "desarrollo":
            rows = [
                r
                for r in json.loads((OLD / "dev.json").read_text())
                if r["bank"] == "466"
            ]
        else:
            filename = "Extra466.jsonl" if tag == "extra" else "Evaluacion466.jsonl"
            rows = [
                r
                for r in map(
                    json.loads,
                    (HERE.parent / "Ciclos462" / filename).read_text().splitlines(),
                )
                if r["tag"] == tag
            ]
    elif num == 472:
        rows = json.loads((WORK / f"472{tag}.json").read_text())
    else:
        raise ValueError(num)
    assert len(rows) == len(m) and {r["key"] for r in rows} == m.keys()
    for r in rows:
        f = m[r["key"]]
        if num == 466:
            assert r["center"] == f["center"]
        r["center"] = f["center"]
        r["track"] = r["center"]["track"]
        r["surface"] = {
            k: v for k, v in f["surface"].items() if k not in ("zones", "times")
        }
        r["regional"] = {
            k: v for k, v in relojes469.predict(f["surface"]).items() if k != "detail"
        }
        r["bank"] = str(num)
    if num == 472:
        history(rows, np.load(WORK / f"472{tag}.npy"), tag)
    for r in rows:
        r["466"] = reader(r)[0]
        r["466S"] = reader(r, adjust=False)[0]
    if use_network:
        import inferir471

        profiles = []
        for r in rows:
            folder = OLD / "local462" if num == 466 else WORK / "local468"
            with np.load(folder / (r["key"] + ".npz"), allow_pickle=False) as f:
                assert f["sha"].item() == r["sha"]
                profiles.append(sample(f))
        x = np.stack(profiles)
        np.save(WORK / f"patch{num}{tag}.npy", x)
        for r, p in zip(rows, inferir471.predict(x), strict=True):
            r["spatial"] = p
    return rows


if __name__ == "__main__":
    from evaluar442 import worker_init

    worker_init()
    dev = run("desarrollo", 466) + run("extra", 466) + run("desarrollo")
    assert len(dev) == 288 and len({r["seed"] for r in dev}) == 32
    train = json.loads((HERE / "nube/matrices.json").read_text())["seeds"]
    assert not set(r["seed"] for r in dev).intersection(*[sum(train.values(), [])])
    (WORK / "dev.json").write_text(json.dumps(dev, allow_nan=False))
