"""Pruebas de mecanismos. Usan verificación, separadas de las métricas de examen."""

import numpy as np
import torch
from capas66 import save
from sensibilidad74 import alter

from bancos76 import HERE, HOME
from entrenar76 import prepare
from inferir76 import load
from mapa76 import predict


def mae(x, truth):
    return float(np.abs(x - truth).mean())


def ranks(scores, valid):
    pairs = valid.reshape(-1, 6)
    mask = pairs[:, [0, 2]] & pairs[:, [1, 3]]
    z = scores.reshape(-1, 6)
    gap = (z[:, [0, 2]] - z[:, [1, 3]])[mask]
    return dict(
        total=len(gap),
        ordered=int((gap > 0).sum()),
        ties=int((gap == 0).sum()),
        median=float(np.median(gap)),
    )


@torch.inference_mode()
def run():
    torch.set_num_threads(2)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    models = [m.to(device) for m in load()]
    a, lab, y = prepare("cpu", HOME)["verifica"]
    x = a.numpy()
    valid = lab[:, 0].numpy() > 0
    target = y[valid, :, 14:27].numpy()

    def compute(inputs, full):
        outputs = []
        for i in range(0, len(inputs), 96):
            batch = torch.from_numpy(inputs[i : i + 96]).to(device)
            vals = []
            for m in models:
                if full:
                    (pred, _, local, _, _), (ambient, clean, _) = m.detailed(batch)
                    vals.append(
                        torch.stack(
                            [
                                ambient,
                                clean,
                                local[..., 1] * 12,
                                pred[:, 28, None, None].expand_as(clean),
                            ]
                        )
                    )
                else:
                    _, ambient, clean, _, _ = m.maps(batch)
                    vals.append(torch.stack([ambient[..., 0], clean[..., 0]]))
            outputs.append(torch.stack(vals).cpu().median(0).values.numpy())
        return np.concatenate(outputs, 1)

    ambient, clean, regional, vote = compute(x, True)
    # Intervenciones separadas. Ni el mapa ni la iluminación ven la referencia canónica.
    altered = alter(x, 0.9, 3.25, 0.12)
    coupled = x.copy()
    drift = (np.linspace(0.0, 1.0, 38) ** 1.5)[None, :, None, None] * np.array(
        [2.0, 3.0, 1.0]
    )
    for j in (0, 3, 6, 9):
        coupled[..., j : j + 3] += drift

    def response(xs):
        a, b = compute(xs, False)
        return dict(
            referenceChange=mae(a[valid], ambient[valid]),
            signalChange=mae(b[valid], clean[valid]),
            sensorChange=mae(xs[valid, :, :, 1], x[valid, :, :, 1]),
            tissueError=mae(b[valid], target),
        )

    loc = response(altered)
    assert loc["referenceChange"] < 1.0e-5

    def metric(s):
        z = s[valid]
        return dict(
            all=mae(z, target),
            last=mae(z[:, -4:], target[:, -4:]),
            center=mae(z[:, :, :5], target[:, :, :5]),
            border=mae(z[:, :, 5:], target[:, :, 5:]),
        )

    # Ablación descriptiva. Destruir la diferencia entre sitios manteniendo el promedio.
    flat = np.repeat(x.mean(2, keepdims=True), 13, axis=2)

    def order(a):
        return ranks(
            np.concatenate(
                [predict(a[i : i + 96])[:, 0] for i in range(0, len(x), 96)]
            ),
            valid,
        )

    report = dict(
        rows=len(x),
        valid=int(valid.sum()),
        local=loc,
        shared=response(coupled),
        green=dict(
            raw=metric(x[..., 1]),
            shaft=metric(x[..., 1] - x[..., 7]),
            references=metric(x[..., 1] - ambient),
            corrected=metric(clean),
            regional=metric(regional),
        ),
        paired=dict(
            spatial=ranks(vote[:, 0, 0], valid),
            independent=order(x),
            uniform=order(flat),
        ),
    )
    save(HERE / "Auditoria.json", report)
    print(report)


if __name__ == "__main__":
    run()
