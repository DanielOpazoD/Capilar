"""Unificar mediciones por película. Sin etiquetas en el lector ni copias hermanas."""

import json
import numpy as np
from rutas490 import WORK
from datos470 import sample


def history(rows, x, tag):
    import inferir452, inferir464, politica453, politica460, reloj460
    from revision460 import safeguard
    from combinar460 import join

    optical = json.loads((WORK / f"optica490{tag}.json").read_text())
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


def prepare(tag):
    from politica465 import reader
    from revision472 import revised
    import relojes469, inferir471

    rows = json.loads((WORK / f"490{tag}.json").read_text())
    maps = json.loads((WORK / f"superficie490{tag}.json").read_text())
    for r in rows:
        r["track"] = maps[r["key"]]["center"]["track"]
    history(rows, np.load(WORK / f"490{tag}.npy"), tag)
    x = []
    for r in rows:
        f = maps[r["key"]]
        r["center"] = f["center"]
        r["track"] = f["center"]["track"]
        r["surface"] = {
            k: v for k, v in f["surface"].items() if k not in ("zones", "times")
        }
        r["regional"] = {
            k: v for k, v in relojes469.predict(f["surface"]).items() if k != "detail"
        }
        r["466"] = reader(r)[0]
        r["466S"] = reader(r, adjust=False)[0]
        with np.load(WORK / "local486" / (r["key"] + ".npz"), allow_pickle=False) as f:
            assert f["sha"].item() == r["sha"]
            x.append(sample(f))
    x = np.stack(x)
    np.save(WORK / f"patch490{tag}.npy", x)
    for r, p in zip(rows, inferir471.predict(x), strict=True):
        r["spatial"] = p
        r["472R"] = revised(r)[0]
    (WORK / f"prior490{tag}.json").write_text(json.dumps(rows, allow_nan=False))
    print(tag, len(rows), flush=True)


def finish(tag):
    from revision478 import revised
    import oculto475, inferir477

    rows = json.loads((WORK / f"prior490{tag}.json").read_text())
    m = json.loads((WORK / f"superficie490{tag}.json").read_text())
    c = json.loads((WORK / f"contacto490{tag}.json").read_text())
    x = np.load(WORK / f"patch490{tag}.npy")
    for r, p in zip(rows, inferir477.predict(x), strict=True):
        r["contact"] = c[r["key"]]
        r["hidden"] = oculto475.predict(m[r["key"]]["surface"])
        r["long"] = p
        r["478R"] = revised(r)[0]
    (WORK / f"rows{tag}.json").write_text(json.dumps(rows, allow_nan=False))
    print("fin", tag, flush=True)


if __name__ == "__main__":
    import sys
    from evaluar442 import worker_init

    worker_init()
    prepare(sys.argv[1])
    finish(sys.argv[1])
