"""Fuentes nuevas independientes de las inspeccionadas al definir la réplica."""

import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from entradas573 import unit
from observacion570 import HERE, WORK
from directa573 import from_trial
import directa573
from cerrar573 import seal, digest

PLAN = {
    "replica": (5741000, 512, False),
    "adversa": (5742000, 512, True),
    "nativa": (0, 12, True),
}


def commitment():
    return dict(
        plan=PLAN,
        version573=digest(HERE / "Sello573.json"),
        codigo={
            k: digest(HERE / k)
            for k in [
                "criterio574.py",
                "replica574.py",
                "validar574.sh",
                "Protocolo574.md",
            ]
        },
    )


def native(entry):
    # El lector es idéntico en ambos bancos. Solo cambia la carpeta de las exportaciones.
    class Folder:
        def __truediv__(self, name):
            assert name == "swift574"
            return WORK / "retos574"

    directa573.WORK = Folder()
    return from_trial(entry)


def generate(name):
    a, n, shift = PLAN[name]
    with ProcessPoolExecutor(4) as pool:
        if name == "nativa":
            source = json.loads((WORK / "retos574/pruebas.json").read_text())
            assert len(source) == 24 * n
            x, rows = zip(*pool.map(native, source, chunksize=4))
        else:
            ids = np.arange(a, a + n)
            data = pool.map(
                unit, ids.tolist(), [shift] * n, np.roll(ids, 37).tolist(), chunksize=8
            )
            x, _, _, rows = zip(*(row for group in data for row in group))
    np.savez(WORK / f"{name}_x.npz", x=x)
    (WORK / f"{name}_y.json").write_text(json.dumps(rows, allow_nan=False))
    print(name, len(rows), "series", flush=True)


if __name__ == "__main__":
    lock = HERE / "Sello574.json"
    if sys.argv[1] == "cerrar":
        assert not lock.exists() and seal() == json.loads(
            (HERE / "Sello573.json").read_text()
        )
        lock.write_text(json.dumps(commitment(), indent=2) + "\n")
    else:
        from inferir573 import infer
        from criterio574 import criteria

        assert json.loads(lock.read_text()) == json.loads(json.dumps(commitment()))
        for name in sys.argv[1:]:
            generate(name)
            with np.load(WORK / f"{name}_x.npz") as dt:
                x = dt["x"]
            z = infer(x)
            c = criteria(x, z)
            np.savez_compressed(
                WORK / f"{name}_salidas.npz", inercial=z, frozen=c["candidate"]
            )
            print(name, "predicción registrada", flush=True)
