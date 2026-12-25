"""Predicciones ciegas. Nunca se abren los archivos de referencia desde este módulo."""

import sys, time, json
import numpy as np
from inferir573 import ARMS, digest, infer
from observacion570 import WORK, HERE


def produce(name):
    assert name in ("ensayo", "cambio", "swift", "calibra")
    source = WORK / f"{name}_x.npz"
    dest = WORK / f"{name}_salidas.npz"
    out = {}
    with np.load(source, allow_pickle=False) as data:
        x = data["x"]
        for arm in (3, 2, 1, 0):
            start = time.monotonic()
            out[ARMS[arm]] = infer(x, arm)
            print(name, arm, round(time.monotonic() - start, 2), flush=True)
        blind = x.copy()
        blind[:, :, 40:46] = 0
        out["sin_textura"] = infer(blind)
        for key, tag in [("swap", "ajeno"), ("empty", "sin_giro")]:
            if key in data:
                out[tag] = infer(data[key])
    np.savez_compressed(dest, **out)
    record = dict(
        entrada=digest(source),
        salida=digest(dest),
        forma=list(x.shape),
        programa=digest(HERE / "inferir573.py"),
    )
    (WORK / f"{name}_recibo.json").write_text(json.dumps(record, indent=2) + "\n")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        produce(name)
