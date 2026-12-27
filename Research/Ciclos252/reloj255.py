"""Modelo auxiliar del tiempo y su error, independiente de la selección del lector 244."""

import numpy as np
from rutas252 import T, ROOT, LAST, DEV
from contrafactual254 import signals
from coherencia249 import posterior, TIME
from bosque231 import apply, export


def neural(net):
    p = (1 - net[:, :, 38]).clip(1e-6, 1)
    q = net[:, :, :38] / p[:, :, None]
    t = q @ TIME
    post = posterior(net)
    median = post[:, 1]
    near = (q * (abs(TIME - median[:, None, None]) < 0.50)).sum(2)
    stable = net[:, :, 156]
    stop = net[:, :, 41]
    return np.column_stack(
        [
            post,
            p.mean(1),
            p.min(1),
            p.std(1),
            stop.max(1),
            stable.mean(1),
            near.mean(1),
            near.min(1),
            np.ptp(t, axis=1),
            net[:, :, 157].max(1),
            t,
            p,
            near,
            stable,
        ]
    )


def design(a, z):
    sig = signals(a["profile"])
    t = 0.5 + np.arange(38) * 0.25
    early = sig[:, :2].mean(1)
    # La red nueva y la de 250 se entrenaron antes de estas cuatro campañas.
    central = 0.5 * (z[:, 1] + a["post"][:, 1])
    raw = [early, sig.std(1), np.diff(sig, axis=1).std(1)]
    for delta in [-2, -1, 0, 1, 2]:
        w = (1 - abs(t - (central + delta)[:, None].clip(0.5, 9.75)) / 0.25).clip(0, 1)
        v = (sig * w[:, :, None]).sum(1)
        raw.extend([v, (v / early.clip(0.02)).clip(-2, 2)])
    # No se emplea ni la aceptación de 244 ni la etiqueta del brazo.
    return central, np.column_stack(
        [
            *raw,
            z,
            z[:, 12:16] - central[:, None],
            a["post"],
            a["post"] - central[:, None],
            a["rg"],
            a["avg"],
            a["stop"],
            a["width"],
            a["low"],
            a["sensitive"],
            a["ready"],
            a["trust"],
        ]
    ).astype("f")


def learn(x, central, y, use):
    from sklearn.ensemble import ExtraTreesRegressor

    subset = use & np.isfinite(y)
    err = y[subset] - central[subset]
    goals = np.column_stack(
        [
            err.clip(-1, 1),
            abs(err) < 0.5,
            abs(err) < 0.25,
            abs(err).clip(0, 1.25),
            (err > 0.4).astype(float) - (err < -0.4).astype(float),
        ]
    )
    model = ExtraTreesRegressor(
        n_estimators=140,
        min_samples_leaf=5,
        max_depth=11,
        random_state=255,
        max_features=0.32,
        n_jobs=3,
    )
    model.fit(x[subset], goals, sample_weight=np.where(central[subset] > 5, 1, 0.5))
    forest = export(model)
    np.testing.assert_allclose(apply(x[:80], forest), model.predict(x[:80]), atol=1e-6)
    return forest


def train(pilot):
    d = np.load(T / "dev.npz")
    a = dict(np.load(LAST / "ajuste.npz"), profile=d["x"])
    if pilot:
        net = np.load(LAST / "red.npz")["net"]
    else:
        from inferir252 import detalle
        import torch

        torch.set_num_threads(1)
        net = detalle(a["profile"])
    z = neural(net)
    t, x = design(a, z)
    pred = np.zeros((len(t), 5))
    for k in DEV:
        use = a["g"] != k
        pred[~use] = apply(x[~use], learn(x, t, a["target"], use))
        print("Reloj", k, flush=True)
    if not pilot:
        np.savez_compressed(
            ROOT / "Reloj255.npz", **learn(x, t, a["target"], np.ones(len(t), bool))
        )
    np.savez(T / ("piloto.npz" if pilot else "gpu.npz"), z=z, clock=pred, center=t)


if __name__ == "__main__":
    import sys

    train("--piloto" in sys.argv)
