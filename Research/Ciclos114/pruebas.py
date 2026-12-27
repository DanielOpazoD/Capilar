"""Pruebas de contrato sin usar una sola etiqueta del examen."""

import torch, numpy as np
from r114.cruce import veto
from r115.calidad import quality
from datos114 import CACHE, ROOT, saturation, read, short
from politica import stages
from r116.red116 import Net, intervention
from historial import bundle, metadata
from motor108 import predict
from auditar108 import causal


def main():
    torch.set_num_threads(1)
    low = np.zeros((3, 39, 150, 4), "f")
    low[:, :, :, :3] = 100
    low[1, 1:6, :127, 0] = 255
    low[2, 1:6, :127, :2] = 255
    sat = quality(saturation(low))
    assert sat[3].tolist() == [False, True, True] and sat[4].tolist() == [
        False,
        False,
        True,
    ]
    torch.manual_seed(444)
    nets = [Net(i).eval() for i in [0, 3, 6, 9]]
    rng = np.random.default_rng(117)
    x = rng.normal(size=(4, 38, 244)).astype("f")
    assert max(causal(nets, x)) < 1e-4
    y = x.copy()
    y[:, :, 96:172] = 3
    old = predict(nets, x)
    new = predict(nets, y)
    assert all(np.array_equal(a, b) for a, b in zip(old, new))
    w = old[13].reshape(4, 4, 38, 3, 3)
    np.testing.assert_allclose(w.sum(3), 1.0, atol=1e-6)
    np.testing.assert_array_equal(w[:, [0, 2], :, 2, :], 0)
    p = read(ROOT / "r117/Politica.json")
    rr, values = bundle(["deriva"], [110, 111])
    origin, anchor, graph, start = metadata(rr)
    ev, why, _ = stages(origin, anchor, graph, start, values, p)
    index = next(i for i, r in enumerate(rr) if r["seed"] == 5100041 and r["slot"] == 3)
    assert graph[index] and not origin[index] and ev["event"][index] is None
    # Alinear el caso aislado, bloque y orden inverso.
    for sl in [np.array([index]), np.arange(len(rr))[::-1]]:
        sub = {k: {j: x[sl] for j, x in d.items()} for k, d in values.items()}
        one = stages(
            *[[a[j] for j in sl] for a in [origin, anchor, graph]], start[sl], sub, p
        )[0]
        for j in one:
            for a, i in zip(one[j], sl):
                b = ev[j][i]
                assert bool(a) == bool(b)
                if a:
                    assert abs(a["t90"] - b["t90"]) < 1e-6
    print("Calidad, prefijos, ramas, pesos, veto histórico y orden verificados.")


if __name__ == "__main__":
    main()
