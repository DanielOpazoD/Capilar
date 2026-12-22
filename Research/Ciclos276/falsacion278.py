"""Cuatro pruebas negativas y equivalencia por lotes en selección 143."""

from campo277 import field, compute
from optica278 import summary, load, compare
from reticula270 import raw
from rutas276 import ROOT, write
import numpy as np


def check():
    original, y, p = load("validation")
    model = dict(np.load(ROOT / "curva278.npz"))
    inputs = raw("validation")
    np.testing.assert_allclose(compute(inputs[:1]), original[:1], atol=2.0e-6)
    ref = summary(original, model)
    np.testing.assert_allclose(summary(original[1:2], model), ref[1:2], atol=1.0e-6)
    order = np.random.default_rng(278).permutation(len(original))
    altered = original.copy()
    altered[:, :, 18:34] = original[order, :, 18:34]
    rows = p.ravel()
    assert np.isfinite(ref).all()

    def one(z):
        a = z[:, :, 0]
        b = ref[:, :, 0]
        return dict(
            **compare(a, y, p),
            shift=float(np.mean(abs((a - b)[rows, -6:].mean(1)))),
            flips=int(
                np.sum((a[rows, -6:].mean(1) < 0.10) != (b[rows, -6:].mean(1) < 0.10))
            ),
        )

    out = {"original": one(ref), "shuffled": one(summary(altered, model))}
    # Perturbación cromática artificial común en el rojo y el verde.
    for tag, scope in [("whole", slice(None)), ("finger", slice(127))]:
        copy = inputs.copy()
        offset = np.linspace(0, 6, 38)[None, :, None]
        for channel, d in [(0, 1), (1, -1)]:
            copy[:, 1:, scope, channel] = (
                copy[:, 1:, scope, channel] + d * offset
            ).clip(0, 255)
        out[tag] = one(summary(field(copy), model))
    shifted = ref.copy()
    shifted -= np.linspace(0, 0.09, 38)[None, :, None]
    out["drift09"] = one(shifted)
    write(ROOT / "Falsacion278.json", out)
    print(
        [(k, round(v["tailMAE"], 3), v["control"], v["flips"]) for k, v in out.items()]
    )


if __name__ == "__main__":
    check()
