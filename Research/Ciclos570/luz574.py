"""El protocolo de luz fija de la app se ensaya sin modificar el criterio 574."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import directa573
from observacion570 import WORK


def trial(entry):
    class Folder:
        def __truediv__(self, name):
            assert name == "swift574"
            return WORK / "luz574"

    directa573.WORK = Folder()
    return directa573.from_trial(entry)


if __name__ == "__main__":
    entries = json.loads((WORK / "luz574/pruebas.json").read_text())
    assert len(entries) == 24 * 13
    with ProcessPoolExecutor(4) as pool:
        x, rows = zip(*pool.map(trial, entries, chunksize=4))
    x = np.stack(x)
    assert np.array_equal(x[::13], x[12::13], equal_nan=True)
    np.savez(WORK / "luz_x.npz", x=x)
    from criterio574 import criteria
    from inferir573 import infer

    z = infer(x)
    selected = criteria(x, z)["candidate"]
    assert np.allclose(selected[::13], selected[12::13], equal_nan=True)
    np.savez_compressed(WORK / "luz_salidas.npz", inercial=z, frozen=selected)
    (WORK / "luz_y.json").write_text(json.dumps(rows, allow_nan=False))
    print("24 pares de entrada idéntica con la lámpara encendida, 312 ensayos")
