"""Pruebas de contrato sobre entrenamiento y desarrollo, antes de la evaluación."""

from inferir122 import *
from aprender123 import *
from r122.red122 import Net
from lector123 import predict_stage


def main():
    torch.manual_seed(120)
    torch.set_num_threads(1)
    rr, p, u, groups = [], {}, None, None
    k = 96
    rows = [r for r in read(folder(k) / "rows.json") if r["idx"] is not None]
    x = np.load(folder(k) / "x.npy")
    p = load_np(folder(k) / "prev.npz")
    nets = [Net(i).eval() for i in range(12)]
    u = infer(nets, x)
    t, ok = targets(rows)
    assert np.allclose(u["distribution"].sum(1), 1)
    assert u["rgbFamilies"].shape == (len(rows), 4, 38, 39)
    anchor, other, prev, starts = meta(rows)
    for m in MODES:
        seed, z, b = inputs(p, u, m)
        fit = train(z, b, seed, t, ok)
        pol = dict(
            mode=m,
            models=[fit],
            cuts=[3] * 4,
            blend=0.3,
            lateBlend=0.2,
            support=0.7,
            floor=0.1,
        )
        result, why, g, f = predict_stage(anchor, other, prev, starts, p, u, pol)
        for ix in (np.array([5]), np.arange(len(t))[::-1]):

            def sub(d):
                return {k: v[ix] for k, v in d.items()}

            one, w, s, r = predict_stage(
                *[[a[j] for j in ix] for a in (anchor, other, prev)],
                starts[ix],
                sub(p),
                sub(u),
                pol,
            )
            for d in g:
                np.testing.assert_allclose(g[d][ix], s[d], atol=1e-5)
            for j, i in enumerate(ix):
                assert why[i] == w[j] and bool(result[i]) == bool(one[j])
                if one[j]:
                    assert abs(result[i]["t90"] - one[j]["t90"]) < 1e-5
        print(m, z.shape, "OK", flush=True)


if __name__ == "__main__":
    main()
