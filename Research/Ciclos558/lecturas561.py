"""Ejecutar los relojes y sus comprobaciones sin consultar la respuesta del simulador."""

import json

import numpy as np

from densidad561 import ALL, read
from paneles558 import HERE, WORK
from pulso561 import scores
from reloj561 import collect
from secuencia560 import CUTS, clip, digest, legacy, limits, predict, setdata


def load2(index):
    import torch

    from onda.train562 import Model

    parent = HERE / "onda"
    path = parent / f"nube/pesos/color{index}.npz"
    card = json.loads(path.with_suffix(".json").read_text())
    assert card["index"] == index and (card["arm"], card["fold"]) == divmod(index, 4)
    assert (
        digest(path) == card["sha256"]
        and digest(parent / "train562.py") == card["model"]
    )
    model = Model()
    with np.load(path, allow_pickle=False) as f:
        model.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files})
    return model.eval()


def potential(u):
    import torch

    from onda.train562 import features

    torch.set_num_threads(1)
    result = []
    with torch.inference_mode():
        source = torch.tensor(u, dtype=torch.float32)
        for j in range(4):
            x = features(source, j)
            for i in range(4):
                net = load2(4 * j + i)
                p = torch.cat([net(a) for a in x.split(128)])
                p[:, :, [0, 1, 3, 4, 9]] = p[:, :, [0, 1, 3, 4, 9]].sigmoid()
                p[:, :, [2, 10, 11]] += 5.0
                p[:, :, 5] = torch.nn.functional.softplus(p[:, :, 5])
                p[:, :, 6] /= 10
                result.append(p.numpy())
    out = np.stack(result, 2)
    assert np.isfinite(out).all()
    return out


def events(v, z, r):
    h = (z[:, :, 59] > 0.5).sum(1) - 1
    i = np.arange(len(h))
    x = r[i, h]
    q = np.median(x, 1)
    for j, key in enumerate(
        [
            "blood",
            "cross",
            "forecast",
            "fraction",
            "due",
            "sigma",
            "speed",
            "remaining",
            "nuisance",
            "stall",
            "lo",
            "hi",
        ]
    ):
        v[key] = q[:, j]
    v["confirmation"] = scores(z)
    v["meanForecast"] = x[:, :, 2].mean(1)
    v["spreadForecast"] = x[:, :, 2].std(1)
    v["spreadCross"] = x[:, :, 1].std(1)
    v["minCross"] = np.quantile(x[:, :, 1], 0.1, axis=1)
    v["rangeForecast"] = q[:, 11] - q[:, 10]
    v["lag"] = v["end"] - q[:, 2]
    for j in range(4):
        y = np.median(x[:, 4 * j : 4 * j + 4], 1)
        v[f"time{j}"] = y[:, 2]
        v[f"cross{j}"] = y[:, 1]
        v[f"stall{j}"] = y[:, 9]
    for lag in (1, 2, 4, 8):
        a = np.median(r[i, h - lag], 1)
        v[f"earlier{lag}"] = a[:, 1]
        v[f"shift{lag}"] = q[:, 2] - a[:, 2]
        v[f"gain{lag}"] = q[:, 3] - a[:, 3]
    for j, back in enumerate((63, 82, 101)):
        inc = z[i, h, back : back + 19]
        for idx, k in enumerate(
            (
                "median",
                "mean",
                "sd",
                "abs",
                "core",
                "outside",
                "advance",
                "decrease",
                "rb",
                "rbSD",
                "bg",
                "bgSD",
                "shaft",
                "shaftSD",
                "ambient",
                "corrected",
                "relative",
                "pos",
                "bothRise",
            )
        ):
            v[f"d{j}_{k}"] = inc[:, idx]
    return v


def measure(d, z, ends, *, both=False):
    a = legacy(d["old"], ends, d["ab"], d["m"])
    x = clip(z, ends)
    u = x[:, :, :60]
    first = predict(u)
    ev = collect(u, first, d, a)
    r = potential(x)
    out = events(ev, x, r)
    if both:
        out.update(
            firstSeries=np.median(first[:, :, 8:, 8], axis=2),
            nuisanceSeries=np.median(r[:, :, :, 8], axis=2),
            potentialSeries=np.median(r[:, :, :, 2], axis=2),
            recoverySeries=np.median(r[:, :, :, 3], axis=2),
        )
    return out


def panel(group):
    d = setdata(group, previous=True)
    z = np.concatenate([read(s) for s in ALL[group]])
    np.testing.assert_array_equal(d["z"], z[:, :, :60])
    return d, z


def calibration(group):
    assert group in ["ajuste", "margen"]
    from referencia562 import truth

    d, z = panel(group)
    for cut in CUTS:
        y = truth(d, cut)
        e = measure(d, z, limits(d, cut))
        assert not set(y) & set(e)
        np.savez(WORK / f"ev-{group}-{cut}.npz", **e, **y)
        print(group, cut, len(z), flush=True)


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        calibration(name)
