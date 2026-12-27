"""Comparación exploratoria en las mismas manos. No interviene en las decisiones."""

from collections import defaultdict

import inferir72
import numpy as np
import torch
from capas66 import save

from banco73 import HERE, ROOT, TEST
from inferir73 import load, predict
from ordenar73 import raw
from politica73 import check


def main(confirmation=False):
    check()
    torch.set_num_threads(3)
    m = load()
    old = inferir72.load()
    hands = defaultdict(lambda: np.zeros(7))
    folders = [ROOT / "repite", ROOT / "repite2"] if confirmation else [ROOT]
    for bank, name in [(b, k) for b in folders for k in TEST]:
        records, obs, x = raw(bank, name)
        ii = [
            k
            for i in range(0, len(x), 6)
            for k in (i, i + 2)
            if obs[k]["nuevo"] == obs[k + 1]["nuevo"] == "ok"
        ]
        values = []
        for i in range(0, len(ii), 28):
            batch = x[np.array([[k, k + 1] for k in ii[i : i + 28]]).reshape(-1)]
            p = np.asarray([r["z"] for r in inferir72.predict(old, batch)])
            q = p[:, :, 2]
            rgb = 0.75 * q.mean(1) + 0.25 * q.min(1)
            current = predict(m, batch, stress=False)[:, 0, :, 0].mean(1)
            a = np.stack([p.mean((1, 2)), rgb, current], 1)
            values.extend(a[::2] > a[1::2])
        for k, (a, b, c) in zip(ii, values, strict=True):
            hands[records[k]["seed"]] += [
                1,
                a,
                b,
                c,
                c and not a,
                a and not c,
                records[k]["T"] >= 7.5,
            ]
        print(name, len(ii), flush=True)
    data = np.stack(list(hands.values()))
    sample = np.random.default_rng(73009).integers(0, len(data), (5000, len(data)))
    a = data[sample].sum(1)
    v = data.sum(0).astype(int)
    import json

    if not confirmation:
        ref = json.loads((HERE / "Pares-examen.json").read_text())["all"]
        assert v[0] == ref["pairs"] and v[3] == ref["correct"]
    save(
        HERE / ("ContrasteB.json" if confirmation else "Contraste.json"),
        dict(
            hands=len(data),
            pairs=int(v[0]),
            mean72=int(v[1]),
            rgb72=int(v[2]),
            mean73=int(v[3]),
            only73=int(v[4]),
            only72=int(v[5]),
            deltaPoints=float((v[3] - v[1]) / v[0] * 100),
            ci=np.quantile(
                100 * (a[:, 3] - a[:, 1]) / a[:, 0], [0.025, 0.975]
            ).tolist(),
        ),
    )


if __name__ == "__main__":
    import sys

    main("--confirmacion" in sys.argv)
