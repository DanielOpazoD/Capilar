"""Datos de desarrollo del lector final, excluyendo la campaña al estimar el desplazamiento 268."""

import numpy as np
from desarrollo264 import dev
from rutas270 import BUILD, LAST, PRIOR, read
from reloj268 import calibrate, features
from regla268 import decide


def development():
    a, d, q = dev()
    obs = np.load(LAST / "dev266.npy")
    c = np.load(LAST / "devcola.npy")
    with np.load(LAST / "dev265.npz") as m:
        z, v = m["z"], m["v"]
    f = BUILD / "ciclos258/dev.npz"
    with np.load(f) as m:
        pairs = m["pairs"]
        np.testing.assert_array_equal(m["profile"], a["profile"])
    dt = calibrate(features(a, obs), a, pairs, 0.25, 0.5, True)
    ok, when, _, s = decide(a, d, q, z, v, c, dt, read(PRIOR / "Regla268.json"))
    return a, d, q, z, v, c, dt, pairs, ok, when, s
