"""Prueba metamórfica de selección con un perfil histórico y redes aleatorias."""

import numpy as np
import torch
from bancos126 import historical, source, inputs
from puerta127 import observe, targets, fit
from motor129 import clock_inputs, clocks, run
from soporte129 import ambiguous
from r128.red128 import Net
from inferir128 import infer


def test():
    torch.manual_seed(129)
    torch.set_num_threads(1)
    r, p, u, _ = historical(96)
    n = 128
    r = r[:n]
    take = lambda d: {j: v[:n] for j, v in d.items()}
    p, u = take(p), take(u)
    nets = [Net(j).eval() for j in range(12)]
    x = np.load(source(96) / "x.npy")[:n]
    w = infer(nets, x)
    a, b, _, start = inputs(r)
    t, ok = targets(r)
    v = observe(p, u, w)
    from motor129 import features

    h, part = ambiguous(v, features(p, u, w))
    seed, xx, _ = clock_inputs(p, u, w)
    rule = dict(
        models=[fit(v, ok.astype(float), True)],
        clocks=[clocks(seed, xx, t, ok)],
        support=[fit(h, ok.astype(float), True)],
        weight=0.35,
        reliability=0.5,
        clock="mixsmooth",
        cut=2.0,
    )
    e, why, z, g = run(a, b, start, p, u, w, rule)
    assert 0 < sum(g["admitted"]) < n
    for key in z:
        rule["clock"] = key
        f, _, _, q = run(a, b, start, p, u, w, rule)
        assert np.array_equal(g["margin"], q["margin"])
        assert [bool(item) for item in f] == [bool(item) for item in e]
    for i in [0, 4, 8]:
        one = lambda d: {j: v[i : i + 1] for j, v in d.items()}
        w1 = infer(nets, x[i : i + 1])
        _, _, zz, gg = run([a[i]], [b[i]], start[i : i + 1], one(p), one(u), w1, rule)
        for j in ("margin", "score"):
            np.testing.assert_allclose(gg[j], g[j][i], atol=2e-4)
    print(n, len(z), len(nets), "correcto")


if __name__ == "__main__":
    test()
