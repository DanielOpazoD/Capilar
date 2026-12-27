"""Invariantes de evidencia, aislamiento por fila e intervalos del lector."""

import numpy as np
from sesgo283 import monotone, AXIS
from regla285 import assess, calibrate
from rutas282 import ROOT, T, read


def subset(obj, i, size):
    if isinstance(obj, dict):
        return {k: subset(v, i, size) for k, v in obj.items()}
    return (
        obj[i]
        if isinstance(obj, np.ndarray) and obj.ndim > 0 and len(obj) == size
        else obj
    )


def unit():
    x = 10 ** (-AXIS / 7.0)
    c = np.vstack([x, np.maximum(x, 0.101), np.zeros(38)])
    t = monotone(c, np.ones_like(c) * 0.03)
    assert abs(t[0, 0] - 7) < 1e-6 and t[0, 1] > 0.025
    assert t[1, 0] == t[2, 0] == 10 and t[1, 1] == 0
    hands = np.repeat(np.arange(20), 4)
    a = np.ones(80)
    result = calibrate(7 * a, 7 * a + np.arange(80) / 100, a, hands, a > 0)
    assert result["rank"] == 19 and abs(result["multiplier"] - 0.75) < 1e-6
    try:
        calibrate(a, a, a, hands, hands < 5)
    except ValueError:
        pass
    else:
        raise AssertionError("calibración pequeña")
    print("Tiempo, ausencia de cruce, censura inicial y agrupación por mano correctos")


def guard(data, rule):
    import copy

    m, v, n, d, z, hands = data
    a = m["a"]
    for key in ["target", "negativeStop", "g", "stable"]:
        a.pop(key, None)
    args = (m, v, n, d, z)
    ok, t, checks, ev = assess(*args, rule)
    assert ev.shape == (len(ok), 28)
    old = a["admitted"]
    assert ok[old].all() and np.array_equal(t[old], a["t"][old])
    ix = np.flatnonzero(ok & ~old)
    if not len(ix):
        raise AssertionError("Sin nuevas admisiones en desarrollo")
    i = np.r_[ix, np.flatnonzero(old)[:10], np.flatnonzero(~ok)[:10]][::-1]
    few = [subset(u, i, len(t)) for u in args]
    b, w, _, r = assess(*few, rule)
    assert np.array_equal(b, ok[i])
    np.testing.assert_allclose(r, ev[i])
    np.testing.assert_allclose(w, t[i])
    small = [subset(u, ix, len(t)) for u in args]
    for j, key, value in [
        (1, "support", 1),
        (1, "hyp", -2),
        (2, "prob", 0),
        (3, "stable", 1),
        (3, "rise", 0),
        (3, "last", 10),
        (3, "adjust", 10),
        (3, "corrected", 0.101),
        (4, None, 0),
    ]:
        f = copy.deepcopy(small)
        if key:
            f[j][key][:] = value
        else:
            f[j][:] = value
        assert not assess(*f, rule)[0].any(), key
    for key, value in [("veto", True), ("available", False), ("late", 0)]:
        f = copy.deepcopy(small)
        f[0]["a"][key][:] = value
        assert not assess(*f, rule)[0].any()
    small[3]["corrected"][0, 0] = np.nan
    try:
        assess(*small, rule)
    except ValueError:
        pass
    else:
        raise AssertionError("aceptó NaN")
    print(
        "Fechas conservadas, independencia de orden y etiquetas, doce contradicciones y rechazo de NaN correctos"
    )
    return ok, t, ev


if __name__ == "__main__":
    import pickle, sys

    unit()
    if "--completo" in sys.argv:
        from sello286 import verify
        from lector286 import compute
        from perfil282 import infer

        verify()
        with open(T / "dev.pkl", "rb") as f:
            data = pickle.load(f)
        ok, t, ev = guard(data, read(ROOT / "Regla285.json"))
        m, v, n, d, z, hands = data
        group = np.load(T.parent / "ciclos258/dev.npz")["campaign"]
        keep = np.flatnonzero(group == 167)[::39]
        u, p = [subset(x, keep, len(t)) for x in (m, v)]
        new = infer(u["a"]["profile"])
        o, w, _, r, lo, hi = compute(u, p, new)
        np.testing.assert_allclose(r, ev[keep], atol=0.0002)
        np.testing.assert_array_equal(ok[keep], o)
        np.testing.assert_allclose(w, t[keep], atol=0.0002)
        assert np.all((lo <= w) & (w <= hi))
        print("Paridad de los pesos exportados en", len(keep), "perfiles")
