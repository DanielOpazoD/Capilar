"""Unión de las decisiones cerradas con la referencia de cada video."""

from rutas246 import T, ROOT, read, write
import numpy as np
from preparar251 import ARCHIVE, TRIAL
from lector250 import batch
from sello250 import verify


def run(name):
    verify()
    out = ROOT / "lecturas" / (name + ".json")
    if out.exists():
        raise FileExistsError(out)
    src = T / "entradas"
    with np.load(src / (name + ".npz")) as f:
        data = dict(f)
    pred = batch(data, np.load(T / "contraste" / (name + ".npy")))
    rows = read(src / (name + ".json"))
    native = name in TRIAL
    if native:
        with np.load(T / "banco" / name[1:] / "referencia.npz") as ref:
            lookup = {k: d[-5:] for k, d in zip(ref["keys"], ref["d"])}
    for r in rows:
        j = r.pop("index")
        if j is None:
            r.update({"250": None, "via": "sin seguimiento"})
        else:
            assert bool(r["244"]) == data["pred244"][j]
            r.update(pred[j])
            if native:
                d = lookup[r["key"]]
                r.update(
                    terminal=bool(
                        r["T"] is not None and abs(d[-1]) <= 0.05 and np.ptp(d) <= 0.02
                    )
                )
            else:
                for k in ("p", "p244", "margen", "cuadrantes"):
                    r.pop(k)
    verify()
    out.parent.mkdir(parents=True, exist_ok=True)
    write(out, rows)
    print(name, len(rows), flush=True)


if __name__ == "__main__":
    import torch, sys

    torch.set_num_threads(1)
    for k in sys.argv[1:]:
        for name in TRIAL if k == "nuevo" else ARCHIVE if k == "archivo" else [k]:
            run(name)
