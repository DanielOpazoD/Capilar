"""Prueba transportable, con mapas de una mano sintética y los modelos guardados."""

import json

import numpy as np

from decision561 import decide
from evaluar562 import run
from lecturas561 import measure
from paneles558 import HERE
from sellar562 import PRED, digest, verify


def check():
    verify()
    sealed = json.loads(PRED.read_text())
    path = HERE / "Repeticion562.npz"
    assert sealed["repeticion"] == digest(path)
    with np.load(path, allow_pickle=False) as data:
        a = data["x"]
        d = dict(m=json.loads(str(data["m"])), ab=data["ab"], old=data["old"])
        ends = data["ends"]
        p = decide(measure(d, a, ends))
        for k, name in [
            ("pred", "pred"),
            ("estimate", "estimate"),
            ("score", "scores"),
        ]:
            np.testing.assert_allclose(
                p[k], data[name], atol=0.0001, rtol=0.00001, equal_nan=True
            )
        # Modificar o borrar los gemelos no cambia la salida de una toma.
        i = np.array([4, 2, 0])
        one = dict(m=[d["m"][j] for j in i], ab=d["ab"][i], old=d["old"][i])
        solo = decide(measure(one, a[i], ends[i]))
        for k in ["estimate", "score", "pred"]:
            np.testing.assert_allclose(
                p[k][i], solo[k], atol=0.0001, rtol=0.00001, equal_nan=True
            )
    print("Coinciden los sellos, los tiempos, las decisiones y el cambio de lote.")


if __name__ == "__main__":
    check()
    run()
