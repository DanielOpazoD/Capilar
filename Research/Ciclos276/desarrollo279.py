"""Entradas del desarrollo fuera de campaña. Sin lectura del archivo ni del examen."""

import numpy as np
from rutas276 import T, BUILD, ROOT, read, LAST
from evidencia274 import development as old
from regla256 import decide
from reloj279 import evidence, calibrate
from hipotesis279 import contrast


def legacy():
    m, _, pairs = old()
    path = BUILD / "ciclos252"
    ok, when, _, _ = decide(
        m["a"],
        np.load(path / "oof254.npy"),
        **dict(np.load(path / "gpu.npz")),
        rule=read(ROOT.parent / "Ciclos252/Regla256.json"),
    )
    np.testing.assert_array_equal(ok, m["a"]["from256"])
    return m, pairs, when


def inputs(m, pairs, when, net):
    curve = np.load(T / "devcurvaRobusta278.npy")
    flat = np.load(T / "devplanaRobusta278.npy")
    prev = np.load(LAST / "dev274.npz")["res"]
    x, v = evidence(m, when, curve, flat, prev, **net)
    v["hyp"] = contrast(v["combined"])
    shifts = calibrate(m["a"], x, pairs)
    return m, x, pairs, v, shifts


def development():
    return inputs(*legacy(), dict(np.load(T / "dev276.npz")))
