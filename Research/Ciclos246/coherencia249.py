"""Separar probabilidad de cruce, estabilización condicional y reloj retrospectivo."""

from rutas246 import ROOT, T, LAST, DEV, write
import numpy as np
from evidencia182 import logistic, apply
from scipy.special import expit
from tiempo226 import learn, shift
from caracteristicas237 import forecast

TIME = 0.375 + 0.25 * np.arange(38)


def nested(logits):
    v = expit(logits)
    cross = v[:, 0]
    # Estados mutuamente excluyentes. La detención es un subconjunto de ausencias.
    return np.stack([cross, cross * v[:, 1], (1 - cross) * v[:, 2], v[:, 3]], 1)


def posterior(net):
    # La masa dentro de cada intervalo se considera uniforme para interpolar la mediana.
    d = net[:, :, :38].mean(1)
    p = d / d.sum(1, keepdims=True).clip(1e-10)
    median = (p.cumsum(1) < 0.5).sum(1).clip(0, 37)
    j = np.arange(len(p))
    center = TIME[median] + 0.25 * (
        0.5 + (0.5 - p.cumsum(1)[j, median]) / p[j, median].clip(1e-10)
    )
    avg = p @ TIME
    # Pérdida suave para desviaciones mayores de medio segundo. Vecindad común para todos.
    dist = TIME[:, None] - TIME
    score = p @ (expit((0.50 - abs(dist)) / 0.075) - 0.25 * abs(dist))
    w = np.exp(16 * (score - score.max(1, keepdims=True)))
    robust = w @ TIME / w.sum(1)
    return np.column_stack([avg, center.clip(0.25, 9.75), robust])


def optical(d):
    y = d["color"]
    z = d["aux"]
    # Ventanas de cuartos de segundo. La última nunca reemplaza el nivel de reposo.
    delta = y[:, :, 1]
    b = delta[:, :2].mean(1)
    tail = delta[:, -4:].mean(1)
    med = delta[:, -8:-4].mean(1)
    res = delta / b[:, None].clip(3)
    residual = tail / b.clip(3)
    slope = med - tail
    drift = z[:, -4:, 7].mean(1)
    noise = np.sqrt(
        0.25
        + delta[:, -4:].var(1)
        + 0.0625 * drift**2
        + (0.10 * z[:, -4:, 1].mean(1)) ** 2
    )
    margin = (0.10 * b - tail) / noise
    quad = z[:, :, 0] == 4
    full = quad[:, -8:].mean(1)
    adequate = (z[:, :, 4] > 0.60).mean(1)
    support = quad.mean(1)
    time = 0.5 + np.arange(38) * 0.25
    stats = [
        b,
        tail,
        slope,
        residual,
        noise,
        margin,
        full,
        adequate,
        support,
        drift,
        b / noise,
    ]
    for a in (y, z, res[:, :, None]):
        stats.extend(
            [
                a[:, :2].mean(1),
                a[:, -4:].mean(1),
                a[:, -8:-4].mean(1),
                a[:, -4:].std(1),
                a.std(1),
            ]
        )
    for off in (-0.5, 0, 0.5, 1):
        w = (
            1 - abs(time[None] - (d["date244"] + off)[:, None].clip(0.5, 9.75)) / 0.25
        ).clip(0, 1)
        stats.extend([(w * res).sum(1), (w * quad).sum(1), (w * z[:, :, 1]).sum(1)])
    return np.column_stack(stats)


def features(d, ratio, net):
    t = d["date244"]
    x = forecast(net[:, :, :156], t)
    post = posterior(net)
    physical = optical(d)
    p = 1 - net[:, :, 38]
    confident = net[:, :, 39] / p.clip(0.001)
    neural = np.column_stack(
        [x["bands"], x["votes"], net[:, :, 156], net[:, :, 157], p, confident]
    )
    old = np.column_stack(
        [d["s"], d["z"], d["u"], d["q238"], d["green"], d["quality"], t]
    )
    joint = np.column_stack([neural, old, physical, ratio])
    # Residuo respecto del lector anterior. Todos los relojes se observan en todas las filas.
    others = np.column_stack(
        [d["clocks"], d["base"], d["t2"], x["time"], x["med"], post]
    )
    dt = (others - t[:, None]).clip(-0.8, 0.8)
    clock = np.column_stack(
        [
            dt,
            abs(dt),
            np.tanh((t - 4.5) / 1.8)[:, None] * dt,
            t,
            x["bands"][:, 0:8],
            x["bands"][:, 8::4],
            x["votes"][:, :8],
            physical[:, :11],
            ratio[:, 3:9],
        ]
    )
    assert np.isfinite(joint).all() and np.isfinite(clock).all()
    late = net[:, :, 19:38].sum(2).mean(1) / p.mean(1).clip(0.001)
    return dict(
        x=joint,
        clock=clock,
        post=post,
        late=late,
        t=t,
        prior=np.minimum(d["z"][:, 0], d["s"][:, 0]),
        trust=confident.mean(1),
        low=p.min(1),
        avg=p.mean(1),
        stop=net[:, :, 41].mean(1),
        sensitive=net[:, :, 157].max(1),
        ready=net[:, :, 156].mean(1),
        width=np.ptp(x["time"], axis=1),
        available=d["quality"],
        admitted=d["pred244"],
        veto=d["admitted"] & ~d["pred244"],
        shift238=d["q238"][:, 7],
        hit238=d["q238"][:, 5],
        oldrisk=d["q238"][:, 4],
        oldlow=d["q238"][:, 9],
        green=d["green"][:, -1],
        optical=physical[:, :11],
        rg=ratio,
    )


def outcomes(t, y):
    c = np.isfinite(t)
    tail = y[:, -5:]
    plateau = c & (np.ptp(tail, axis=1) <= 0.02) & (abs(tail[:, -1]) <= 0.05)
    return c, plateau, y[:, 0] > 0


def fit(f, t, y, mask):
    pos, stable, stop = outcomes(t, y)
    assert not (stop & pos).any()
    ok = mask & pos
    no = mask & ~pos
    good = ok & (f["prior"] > 1.2) & (f["avg"] > 0.55)
    near = mask & (pos | stop)
    return dict(
        cross=logistic(f["x"][mask], pos[mask], 110),
        terminal=logistic(f["x"][ok], stable[ok], 180),
        stop=logistic(f["x"][no], stop[no], 130),
        hit=logistic(f["x"][ok], abs(t[ok] - f["t"][ok]) < 0.5, 135),
        against=logistic(f["x"][near], pos[near], 130),
        correction=learn(f["clock"], t, f["t"], good),
    )


def predict(f, m):
    return np.column_stack(
        [
            *[
                apply(f["x"], m[k])
                for k in ["cross", "terminal", "stop", "hit", "against"]
            ],
            shift(f["clock"], m["correction"]),
        ]
    )


def train(pilot):
    from preparar251 import development

    d = development()
    if pilot:
        net = np.load(LAST / "red.npz")["net"]
    else:
        import torch
        from inferir250 import detalle

        torch.set_num_threads(1)
        net = detalle(d["x"])
        np.savez(T / "red.npz", net=net)
    t = d["t"]
    g = d["g"]
    y = d["y"]
    f = features(d, np.load(T / "contraste/dev.npy"), net)
    cv = np.zeros((len(t), 6))
    for k in DEV:
        idx = g == k
        cv[idx] = predict({n: a[idx] for n, a in f.items()}, fit(f, t, y, ~idx))
    pos, stable, stop = outcomes(t, y)
    from reloj250 import train as clock_train

    tree = clock_train(d, f, t, g, pilot)
    if not pilot:
        write(ROOT / "Modelo249.json", fit(f, t, y, np.ones(len(t), bool)))
    folder = T / ("piloto.npz" if pilot else "ajuste.npz")
    np.savez(
        folder,
        **{n: a for n, a in f.items() if n not in ["x", "clock"]},
        target=t,
        g=g,
        stable=stable,
        negativeStop=stop,
        cv=cv,
        tree=tree,
    )
    print(
        "Desarrollo",
        len(t),
        f["admitted"].sum(),
        "Brier",
        ((nested(cv)[:, :3] - np.column_stack([pos, stable, stop])) ** 2).mean(0),
    )


if __name__ == "__main__":
    import sys

    train("--piloto" in sys.argv)
