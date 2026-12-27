"""Verificar la independencia de cada decisión y los controles ante explicaciones alternativas."""

import numpy as np
from rutas276 import ROOT, PRIOR, read
from desarrollo279 import development
from regla274 import decide as prior
from regla280 import decide
from hipotesis279 import contrast
from reloj279 import crossings, AXIS
from sello280 import verify


def checks(m, x, pairs, v, shifts):
    a = m["a"]
    old = a["admitted"]
    rule = read(ROOT / "Regla280.json")
    prev = prior(**m, rule=read(PRIOR / "Regla274.json"))[0]
    data = dict(m=m, v=v, shifts=shifts, ok274=prev, rule=rule)
    ok, when, _, s = decide(**data)
    assert ok[old].all()
    new = ok & ~old
    assert new.any()
    if not rule["extend"]:
        assert np.all(a["from256"][new])
    idx = np.r_[
        np.flatnonzero(new), np.flatnonzero(old)[:16], np.flatnonzero(~ok)[:10]
    ][::-1]

    def subset(z, ii):
        if isinstance(z, dict):
            return {
                k: subset(u, ii)
                for k, u in z.items()
                if k not in ("target", "g", "seed", "slot")
            }
        if isinstance(z, np.ndarray) and z.shape[:1] == old.shape:
            return z[ii]
        return z

    for ii in [idx, *[np.array([i]) for i in idx]]:
        keep, t, _, scores = decide(**subset(data, ii))
        np.testing.assert_array_equal(ok[ii], keep)
        np.testing.assert_allclose(when[ii], t, atol=1.0e-6)
        np.testing.assert_allclose(s[ii], scores, atol=1.0e-6)
    for key, val in [
        ("stable", 0.15),
        ("support", 0.18),
        ("sensitivity", 0.25),
        ("contrast", 0.0),
        ("end", 10.0),
    ]:
        u = dict(v)
        u[key] = v[key].copy()
        u[key][new] = val
        decision = decide(**dict(data, v=u))[0]
        np.testing.assert_array_equal(decision, old)
    for j in [1, 2, 4, 5]:
        hyp = v["hyp"].copy()
        hyp[new, j] = -10.0
        np.testing.assert_array_equal(decide(**dict(data, v=dict(v, hyp=hyp)))[0], old)
    for name in ("hyp", "track", "net", "combined"):
        invalid = v[name].copy()
        invalid.flat[0] = np.nan
        try:
            decide(**dict(data, v=dict(v, **{name: invalid})))
        except ValueError:
            pass
        else:
            raise AssertionError(name)
    print(
        "Identidad por fila, preservación, datos no finitos y nueve contradicciones superadas"
    )


def curves():
    good = 10 ** (-AXIS / 7)
    stop = np.maximum(good, 0.11)
    late = 10 ** (-AXIS / 9)
    twice = good.copy()
    twice[31:34] = 0.16
    z = np.stack([good, stop, late, twice])
    left, right = crossings(z)
    assert (
        abs(left[0] - 7) < 0.05
        and right[1] == 10
        and left[2] > 8
        and right[3] > left[3] + 0.5
    )
    k = contrast(z)
    assert np.all(k[0, [1, 2, 4, 5]] > 0) and k[1, 1] < 0 and k[2, 2] < 0
    print("Cruce, detención, cruce posterior y recidiva verificados")


if __name__ == "__main__":
    import sys

    curves()
    if "--solo-curvas" not in sys.argv:
        verify()
        checks(*development())
