"""Evidencia física, distribución de tiempos y alternativas de estancamiento."""

import numpy as np
from persistencia234 import AXIS, physical
from reloj178 import summary


def forecast(q, when):
    cells = q[:, :, :38]
    mu, sd, t, pk, mass = [
        np.stack(parts, 1)
        for parts in zip(*(summary(m[:, :39]) for m in q.transpose(1, 0, 2)))
    ]
    avg = q.mean(1)
    mm, ss, med, peak, maximum = summary(avg[:, :39])
    mean = 1 - q[:, :, 38]
    trust = q[:, :, 39:41] / mean[:, :, None].clip(0.001)
    log = -np.log(q[:, :, 38].clip(1e-7))
    stop = q[:, :, 41]

    def describe(a):
        return [a.mean(1), a.min(1), a.max(1), a.std(1)]

    votes = np.column_stack(
        [
            *describe(log),
            *describe(trust[:, :, 0]),
            *describe(trust[:, :, 1]),
            *describe(stop),
            *describe(mass),
            *describe(sd),
            *describe(abs(t - when[:, None])),
            np.ptp(t, 1),
            mm - med,
            peak - med,
            ss,
            maximum,
        ]
    )
    # El campo 42 en adelante expresa el déficit residual, separado de la masa de cruce.
    residual = q[:, :, 42:].reshape(len(q), 4, 38, 3)
    lower, mid, upper = residual.mean(1).transpose(2, 0, 1)
    ends = mid[:, -4:]
    up = upper[:, -4:]
    width = up - lower[:, -4:]
    between = residual[:, :, :, -2].std(1)
    pieces = [
        ends.mean(1),
        ends.std(1),
        up.mean(1),
        width.mean(1),
        (ends[:, 0] - ends[:, -1]),
        between[:, -4:].mean(1),
        (up < 0.1).mean(1),
        ((0.10 - ends) / width.clip(0.01)).mean(1),
    ]
    # Predicción retrospectiva. Estos cuantiles no forman parte de la prueba local de prefijos.
    for offset in (-0.5, 0, 0.25, 0.5, 1.0):
        target = when + offset
        w = np.maximum(0, 1 - abs(AXIS[None] - target[:, None]) / 0.25)
        w /= w.sum(1, keepdims=True).clip(0.0001)
        pieces.extend(
            [(w * v).sum(1) for v in (mid - 0.10, upper - mid, mid - lower, between)]
        )
    bands = np.column_stack(pieces)
    return dict(
        time=t,
        votes=votes,
        med=med,
        bands=bands,
        tail=up.mean(1),
        near=stop.mean(1),
        risk=log.mean(1),
        accuracy=trust[:, :, 0].mean(1),
    )


def features(a, net, physical_data=None):
    t = a["base"]
    stage, valid, global_x = (
        physical(a["x"], t) if physical_data is None else physical_data
    )
    f = forecast(net, t)
    s = a["s"]
    z = a["z"]
    u = a["u"]
    common = np.column_stack([s, z, u[:, :4], a["c"], a["h"], t, a["t2"] - t])
    # Una fuente puede fallar de manera común a varias redes. Las puntuaciones se combinan como variables correlacionadas.
    witnesses = np.column_stack([global_x, f["bands"], f["votes"], common])
    times = np.column_stack([a["clocks"], f["time"], f["med"]])
    d = (times - t[:, None]).clip(-0.7, 0.7)
    speed = np.tanh((t - 4.5) / 1.5)
    design = np.column_stack(
        [
            d,
            abs(d),
            d * speed[:, None],
            t,
            speed,
            f["votes"][:, :8],
            f["bands"][:, :8],
            f["bands"][:, 8::4],
        ]
    )
    return dict(
        stage=stage,
        valid=valid,
        physical=global_x,
        joint=witnesses,
        time=design,
        t=t,
        c=a["c"],
        h=a["h"],
        prior=np.minimum(s[:, 0], z[:, 0]),
        risk=f["risk"],
        near=f["near"],
        accuracy=f["accuracy"],
        tail=f["tail"],
        spread=np.ptp(f["time"], 1),
        delay=abs(f["med"] - t),
        med=f["med"],
        old=u,
    )
