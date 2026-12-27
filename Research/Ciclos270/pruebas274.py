"""Casos adversos del lector. Se ejecutan sobre desarrollo, nunca adaptan parámetros."""

from rutas270 import ROOT, read
from evidencia274 import development
from regla274 import decide
from sello274 import verify
import numpy as np


def check(inputs):
    rule = read(ROOT / "Regla274.json")

    def run(**changes):
        return decide(**dict(inputs, **changes), rule=rule)

    a = inputs["a"]
    ok, when, _, scores = run()
    old = a["admitted"]
    assert np.all(ok[old]) and np.isfinite(scores).all()
    extra = ok & ~old
    assert (
        extra.sum()
        == read(ROOT / "Desarrollo274.json")["policies"]["limitada"]["extra"]["n"]
    )
    # Quitar el desenlace y el identificador. Mantener los mismos valores en otro orden.
    ix = np.r_[
        np.flatnonzero(extra), np.flatnonzero(old)[:12], np.flatnonzero(~ok)[-10:]
    ][::-1]

    def subset(v, i):
        if isinstance(v, dict):
            return {
                k: subset(u, i)
                for k, u in v.items()
                if k not in ["target", "g", "slot", "seed"]
            }
        return v[i] if isinstance(v, np.ndarray) and v.shape[:1] == ok.shape else v

    for idx in [ix, *[np.array([i]) for i in ix]]:
        test, date, _, s = decide(**subset(inputs, idx), rule=rule)
        np.testing.assert_array_equal(ok[idx], test)
        np.testing.assert_allclose(date, when[idx], atol=1e-6)
        np.testing.assert_allclose(s, scores[idx], atol=1e-6)
    for k, ix, value in [
        ("alt", 4, -1),
        ("alt", 6, 0.36),
        ("opt", 2, 0.15),
        ("net", 6, 0.4),
        ("risk", slice(None), 1),
        ("mean", slice(-6, None), 0.15),
    ]:
        z = inputs[k].copy()
        z[extra, ix] = value
        np.testing.assert_array_equal(run(**{k: z})[0], old)
    for k, value in [("available", False), ("veto", True), ("late", 0.5)]:
        z = a[k].copy()
        z[extra] = value
        np.testing.assert_array_equal(run(a=dict(a, **{k: z}))[0], old)
    bad = inputs["opt"].copy()
    bad[0, 2] = np.nan
    try:
        run(opt=bad)
    except ValueError:
        pass
    else:
        raise AssertionError("Se aceptó evidencia no finita")
    print(
        "Conservación, orden, casos individuales, 9 contraejemplos y datos incompletos comprobados"
    )


if __name__ == "__main__":
    verify()
    check(development()[0])
