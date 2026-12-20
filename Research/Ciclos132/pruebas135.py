"""Controles de no anticipación, invariancia y reproducibilidad."""

import numpy as np
import torch
from bancos132 import folder, source, load_np, read, ROOT, write, PAST
from inferir134 import infer, load
from rasgos133 import add134
from puerta135 import calculate, message
from grupos133 import dataset


def audit():
    torch.set_num_threads(1)
    policy = read(ROOT / "r135/Politica.json")
    data = dataset(True)
    z = calculate(data, policy)
    swapped = {}
    for time in [0.5, 5.799, 5.801, 7.699, 7.701, 8.0, 9.75]:
        a = dict(
            data,
            d=np.full_like(data["d"], time),
            newD=np.full_like(data["newD"], time),
            space=np.full_like(data["space"], time),
            newSpace=np.full_like(data["newSpace"], time),
        )
        w = calculate(a, policy)
        assert np.array_equal(z["accept"], w["accept"])
        swapped[time] = int((z["accept"] != w["accept"]).sum())
    x = np.load(source("125") / "x.npy")[:18]
    models = load()
    pred = infer(models, x)
    diff = []
    for j in (6, 18, 21, 29):
        y = x.copy()
        y[:, j + 1 :, :] += 2.0
        future = infer(models, y)
        for name in ["q", "prob", "curve", "deficit"]:
            err = float(abs(future[name][:, : j + 1] - pred[name][:, : j + 1]).max())
            assert err < 1e-5
            diff.append(err)
        # Truncar el tensor además de cambiar su sufijo. Descartar cabezas terminales.
        for m in models:
            with torch.inference_mode():
                u = m(torch.tensor(x[:4], dtype=torch.float32))
                # La cabeza retrospectiva tiene 38 clases fijas. Sólo recortar esa
                # salida para sumarla a un vector corto, sin tocar la rama causal.
                handle = m.time_classes.register_forward_hook(
                    lambda module, args, out: out[:, : j + 1]
                )
                try:
                    v = m(torch.tensor(x[:4, : j + 1], dtype=torch.float32))
                finally:
                    handle.remove()
                for key in [20, 21]:
                    err = float((u[key][:, : j + 1] - v[key]).abs().max())
                    assert err < 2e-5
                    diff.append(err)
    for i in [0, 120, 1550, 5020, 9471, 15697]:
        one = calculate({k: v[i : i + 1] for k, v in data.items()}, policy)
        assert one["accept"][0] == z["accept"][i]
        np.testing.assert_allclose(one["when"][0], z["when"][i], atol=1e-6)
    assert "10 s" in message(dict(t90=8.0)) and "10 s" in message(dict(t90=9.45))
    assert "sin confirmar" in message(None) and "Indeterminado" in message(None, False)
    assert "12" not in message(dict(t90=12.0))
    write(
        ROOT / "r135/Pruebas.json",
        dict(
            profiles=len(data["t"]),
            flips=swapped,
            networks=len(models),
            maxDiff=max(diff),
            checks=len(diff),
            minWeight=float(z["weights"].min()),
            maxWeight=float(z["weights"].max()),
        ),
    )


if __name__ == "__main__":
    audit()
