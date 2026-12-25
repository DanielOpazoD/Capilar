"""Comprobación retrospectiva en los archivos 520R, ya conocidos por el proyecto."""

import torch
import json
import numpy as np
from rutas526 import HERE
from lector526 import interpret, verify
from metricas526 import measures, type_error


def run():
    torch.set_num_threads(1)
    verify(True)
    with np.load(HERE.parent / "Ciclos516/Entradas520R.npz", allow_pickle=False) as z:
        rows = json.loads(z["meta"].item())
        features = json.loads(z["features"].item())
        xx = z["x"]
    assert len(rows) == 216 and len(set(r["seed"] for r in rows)) == 24
    for r, f, x in zip(rows, features, xx, strict=True):
        signal = json.loads(f)
        q = interpret(signal, None if "reject" in signal else x)
        for m in ("496", "526"):
            r[m] = q[m]
    out = {k: measures(rows, k) for k in ("496", "526")}
    out["changes"] = [
        dict(seed=r["seed"], crf=r["crf"], truth=r["T"], error=type_error(r, "526"))
        for r in rows
        if r["496"] != r["526"]
    ]
    (HERE / "Historial526.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(out["changes"])


if __name__ == "__main__":
    run()
