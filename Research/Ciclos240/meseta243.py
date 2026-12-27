"""Calibración sobre campañas completas. Contrastar la observación física con los pronósticos."""

import numpy as np
from evidencia182 import logistic, apply
from caracteristicas237 import forecast
from tiempo226 import learn, shift
from rutas240 import DEV, T, LAST, ROOT, write
from scipy.special import expit


def endpoint(t, y):
    tail = y[:, -5:]
    return np.isfinite(t) & (np.ptp(tail, axis=1) <= 0.02) & (abs(tail[:, -1]) <= 0.05)


def signals(a, v, net):
    t = a["base"]
    f = forecast(net[:, :, :156], t)
    ready, sens = net[:, :, 156], net[:, :, 157]
    prob = 1 - net[:, :, 38]
    safe = net[:, :, 39] / prob.clip(0.001)
    prior = np.minimum(a["s"][:, 0], a["z"][:, 0])
    d = (np.column_stack([f["time"], f["med"], a["clocks"]]) - t[:, None]).clip(-1, 1)
    # Contrastes relativos. Ninguna probabilidad se multiplica como si los motores fueran independientes.
    neural = np.column_stack(
        [
            f["bands"],
            f["votes"],
            ready,
            sens,
            prob,
            safe,
            ready.mean(1),
            sens.max(1),
            np.ptp(ready, 1),
            np.ptp(sens, 1),
        ]
    )
    basic = np.column_stack([neural, a["s"], a["z"], a["u"][:, :4], prior, t])
    combined = np.column_stack([basic, v["features"]])
    timings = np.column_stack(
        [d, abs(d), np.tanh((t[:, None] - 4.5) / 1.5) * d, f["bands"][:, 8::4], t]
    )
    return dict(
        available=v["available"],
        joint=combined,
        green=v["features"],
        neural=neural,
        basic=basic,
        timing=timings,
        prior=prior,
        ready=ready.mean(1),
        sensitive=sens.max(1),
        risk=f["risk"],
        low=prob.min(1),
        hit=safe.mean(1),
        width=np.ptp(f["time"], 1),
        tail=f["tail"],
        near=f["near"],
        base=t,
        med=f["med"],
        vote=v["margin"][:, 1],
        lower=v["margin"][:, -1],
        agree=v["agreement"],
    )


def fit(f, t, y, keep):
    pos = np.isfinite(t)
    hit = abs(t - f["base"]) < 0.5
    close = keep & (pos | (y[:, 0] > 0))
    good = keep & pos
    pres = good & (f["prior"] > 1) & (f["risk"] > 1)
    stable = endpoint(t, y)
    # Todas las regularizaciones son fijas. Ajustar incluso los controles que no activan el motor anterior.
    return dict(
        cross=logistic(f["joint"][keep], pos[keep], 90),
        versus=logistic(f["joint"][close], pos[close], 105),
        green=logistic(f["green"][keep], pos[keep], 80),
        basic=logistic(f["basic"][keep], pos[keep], 70),
        stable=logistic(f["joint"][keep], stable[keep], 85),
        success=logistic(f["joint"][good], hit[good], 110),
        clock=learn(f["timing"], t, f["base"], pres),
    )


def predict(f, m):
    return np.column_stack(
        [
            *[
                apply(f["joint"], m[k])
                for k in ["cross", "versus", "stable", "success"]
            ],
            apply(f["green"], m["green"]),
            apply(f["basic"], m["basic"]),
            shift(f["timing"], m["clock"]),
        ]
    )


def train(d, v, net):
    t = d["t"]
    g = d["g"]
    y = d["y"]
    X = signals(d, v, net)
    allrows = np.ones(len(t), bool)
    pred = np.zeros((len(t), 7))
    for k in DEV:
        ids = g == k
        pred[ids] = predict(
            {name: val[ids] for name, val in X.items()}, fit(X, t, y, ~ids)
        )
    model = fit(X, t, y, allrows)
    result = {k: v for k, v in X.items() if v.ndim == 1}
    return result | dict(
        cv=pred, target=t, positive=np.isfinite(t), terminal=endpoint(t, y), g=g
    ), model


def development(mock=False):
    d = dict(np.load(LAST / "desarrollo.npz"))
    v = dict(np.load(T / "verde.npz"))
    q = np.load(LAST / "pronostico.npz")["n"]
    if mock:
        p = q[:, :, 42:].reshape(len(q), 4, 38, 3)
        ready = (1 - q[:, :, 38]) * expit((0.05 - p[:, :, -1, 1]) * 40)
        sens = q[:, :, 41]
        net = np.concatenate([q, np.stack([ready, sens], 2)], 2)
    else:
        import torch
        from inferir242 import detalle

        torch.set_num_threads(1)
        net = detalle(d["x"])
        np.savez(T / "red.npz", net=net)
    result, m = train(d, v, net)
    if not mock:
        write(ROOT / "Calibracion243.json", m)
    np.savez(T / ("aprox.npz" if mock else "ajuste.npz"), **result)


if __name__ == "__main__":
    import sys

    development("--piloto" in sys.argv)
