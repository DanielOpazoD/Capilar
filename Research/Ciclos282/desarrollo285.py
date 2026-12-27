"""Separar el entrenamiento del reloj de los datos de calibración de intervalos."""

import numpy as np
from rutas282 import T, BUILD, ROOT
from desarrollo279 import development
from sesgo283 import design, learn_bias, adjust
from reticula264 import labels
from reconstruir284 import fit, predict


def regress(m, v, pairs, net, save=False):
    a = m["a"]
    d = design(m, v, net)
    group = a["g"]
    truth = labels("dev")
    col = d["fused"].copy()
    obs = np.zeros((len(col), 5))
    out = np.full((len(group), 11), np.nan)
    for k in [149, 155, 161, 167]:
        train = (group != 167) & (group != k)
        held = group == k
        model = fit(a, d, pairs, train)
        bias = learn_bias(
            d, truth, train & (a["late"] > 0.5) & (a["t"] > 4.5) & (truth[:, 0] > 0.2)
        )
        rows = {key: val[held] for key, val in d.items()}
        obs[held], col[held] = adjust(rows, bias)
        out[held] = predict(rows, model)
        if k == 167 and save:
            np.savez_compressed(ROOT / "Nivel283.npz", **bias)
            np.savez_compressed(ROOT / "Retro284.npz", **model)
    assert np.isfinite(out).all()
    d.update(corrected=col, adjust=obs)
    return d, out


def inputs(save=False):
    m, _, pairs, v, shifts = development()
    net = dict(np.load(T / "dev282.npz"))
    a = m["a"]
    with np.load(BUILD / "ciclos258/dev.npz") as raw:
        assert np.array_equal(a["profile"], raw["profile"])
        hands = raw["seed"]
        np.testing.assert_allclose(a["target"], raw["target"], atol=1e-5)
    return m, v, net, *regress(m, v, pairs, net, save), hands
