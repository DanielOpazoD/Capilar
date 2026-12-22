"""Comparaciones de desarrollo antes de abrir los bancos, con exclusión de campañas en el reloj."""

import numpy as np
from rutas264 import ROOT, LAST, DEV, T, write
from desarrollo264 import dev
from calibrar262 import counts
from regla268 import decide
from reloj268 import fit, features, calibrate


def alternatives():
    base = dict(
        margin=1.25,
        late=0.55,
        floor=0.35,
        net=0.8,
        stop=0.25,
        residual=0.1,
        gap=0.50,
        single=0.75,
        common=0,
    )
    return dict(
        moderada=base,
        protegida=dict(base, margin=1.5, single=0.85),
        estricta=dict(base, margin=1.5, late=0.7, net=0.9, single=0.90, gap=0.4),
        doble=dict(base, single=1.0),
        amplia=dict(base, single=0.55, margin=1.0),
        conservadora=dict(base, margin=1.25, single=0.85, common=1),
    )


def train(name=None):
    a, d, q = dev()
    with np.load(LAST / "dev.npz") as r:
        pairs = r["pairs"]
        np.testing.assert_array_equal(a["profile"], r["profile"])
    c = np.load(T / "devcola.npy")
    y = a["target"]
    t = a["t"]
    x = features(a, np.load(T / "dev266.npy"))
    slow = (y >= 6) & (y < 8)
    old = a["admitted"]
    allrows = np.ones(len(y), bool)
    ablation = []
    for broad in [True, False]:
        for alpha in [0.25, 1.0, 3.0]:
            delta = calibrate(x, a, pairs, alpha, 0.5, broad)
            if broad and alpha == 0.25:
                dt = delta
            for blend in [0.33, 0.66, 1.0]:
                v = a["proposed"]
                now = v + blend * (t + delta - v) * (a["late"] > 0.8)
                ablation.append(
                    dict(
                        broad=broad,
                        penalty=alpha,
                        weight=blend,
                        oldSlow=counts(old, now, y, slow),
                        extra262=counts(a["from262"] & ~old, now, y, allrows),
                    )
                )
    with np.load(T / "dev265.npz") as data:
        z, v = data["z"], data["v"]
    rules = alternatives()
    out = {}
    for label, rule in rules.items():
        m, date, tests, scores = decide(a, d, q, z, v, c, dt, rule)
        add = m & ~old
        out[label] = dict(
            rule=rule,
            total=counts(m, date, y, allrows),
            slow=counts(m, date, y, slow),
            extra=counts(add, date, y, allrows),
            folds={str(k): counts(m, date, y, slow & (a["g"] == k)) for k in DEV},
            removed={
                k: counts(
                    ~old
                    & np.logical_and.reduce([z for j, z in tests.items() if j != k]),
                    date,
                    y,
                    allrows,
                )
                for k in tests
            },
        )
        print(label, out[label]["slow"], out[label]["extra"], flush=True)
    if name is None:
        for i in np.where((a["from256"] | a["from262"]) & ~old)[0]:
            print(
                int(a["from256"][i]),
                int(a["from262"][i]),
                round(y[i], 2),
                np.round(scores[i], 2),
            )
        return
    assert out[name]["total"]["fp"] == 0 and out[name]["slow"]["hit"] > 341
    write(
        ROOT / "Desarrollo268.json",
        dict(ablation=ablation, alternatives=out, selected=name),
    )
    write(ROOT / "Regla268.json", rules[name])
    np.savez(ROOT / "Reloj268.npz", *fit(x, a, allrows, pairs, 0.25, 0.5, True))


if __name__ == "__main__":
    import sys

    train(*sys.argv[1:])
