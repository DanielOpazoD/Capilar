"""La puerta no recibe fechas, pronósticos ni cifras de los lectores de referencia."""

import numpy as np
import torch
from motores133 import calibrate, apply
from evidencia108 import sigmoid
from bancos138 import prev, PAST


class Encoded(Exception):
    pass


@torch.inference_mode()
def witness(x, models):
    # Salir del modelo antiguo tras el codificador. No ejecutar su reloj.
    def stop(layer, args, encoded):
        raise Encoded(encoded)

    def detect(model, batch):
        handle = model.blocks.register_forward_hook(stop)
        try:
            model(batch)
            raise AssertionError("no se interrumpió el reloj")
        except Encoded as state:
            f = state.args[0]
            return model.detect(
                torch.cat([f[:, -1], f[:, -5:].mean(1), f.mean(1)], 1)
            ).squeeze(1)
        finally:
            handle.remove()

    parts = []
    for i in range(0, len(x), 96):
        batch = torch.as_tensor(x[i : i + 96], dtype=torch.float32)
        v = torch.stack([detect(m, batch) for m in models], 1)
        parts.append(v.reshape(len(batch), 4, 3).mean(2).numpy())
    return np.concatenate(parts)


def witnesses(x):
    from pesos128 import load as m128
    from pesos134 import load as m134

    return np.column_stack([witness(x, m128()), witness(x, m134())])


def old_votes():
    blocks = []
    for k in PAST:
        a = np.load(prev.folder(k) / "134.npz")["exists"]
        if k in prev.NEW:
            from bancos138 import source, nets128

            b = witness(np.load(source(k) / "x.npy"), nets128())
        else:
            b = np.load(prev.past.folder(k) / "128.npz")["exists"]
        blocks.append(np.column_stack([b, a]))
    return np.concatenate(blocks)


def evidence(z, ref):
    # Cada estimación depende sólo de ventanas observadas. La persistencia es
    # una estimación neuronal entrenada con tres muestras seguidas desde el cruce.
    d = z["level"].astype(float)
    v = z["vote"].astype(float)
    s = z["stable"].astype(float)
    std = z["sigma"].astype(float)
    allv = np.column_stack([v[:, :, -1], s[:, :, -1], ref])
    score = allv.mean(1)
    whole = d[:, :2].mean(1)
    recent = whole[:, -3:]
    active = v[:, :, -3:].mean(1)
    partitions = s[:, 2:, -2:].mean(2)
    # Precisa corroboración de los dos subconjuntos espaciales y la señal global.
    # No se usan votos de otras tomas ni del gemelo simulado.
    return dict(
        terminal=recent.max(1),
        consecutive=active.min(1),
        split=partitions.min(1),
        present=s[:, :2, -1].mean(1),
        score=score,
        prior=ref.mean(1),
        inputs=np.column_stack(
            [
                allv,
                allv.std(1),
                allv.min(1),
                v[:, :, -4:].mean(2),
                s[:, :, -4:].mean(2),
                z["freeze"],
                z["flat"],
                v[:, :, -1] - z["freeze"],
                s[:, :, -1] - z["flat"],
                d[:, :, -4:].mean(2),
                d[:, :, -1],
                std[:, :, -3:].mean(2),
                whole[:, :3].mean(1),
                recent.std(1),
                recent.max(1),
                whole[:, -8:-4].mean(1) - recent.mean(1),
                whole.min(1),
                np.abs(np.diff(whole, axis=1)).mean(1),
                d.std(1)[:, -4:].mean(1),
                np.abs(d[:, 2] - d[:, 3]).mean(1),
                np.minimum(whole[:, -5:].max(1), 0.6),
                np.abs(ref[:, :4] - ref[:, 4:]).mean(1),
            ]
        ),
    )


def sustained(f):
    return (
        (f["terminal"] <= 0.10)
        & (f["consecutive"] > 0)
        & (f["split"] > 0)
        & (f["present"] > 0)
        & (f["prior"] > 0)
    )


def scores(f, m):
    return np.column_stack(
        [f["score"], f["prior"], *[apply(f["inputs"], p) for p in m]]
    )


def confirm(f, policy):
    safe = sustained(f)
    value = scores(f, policy["models"]) @ np.array(policy["weights"])
    return safe & (value > policy["cut"]), value - policy["cut"]


def train(f, data):
    from desarrollo139 import summary

    # Ajuste sólo en bancos hasta el 113. Calibración en las cuatro rondas
    # posteriores con las tres condiciones de cada una, sin reutilizar manos.
    y = data["ok"]
    fit = data["batch"] < 18
    hard = f["score"] > -1.5
    x = f["inputs"]
    models = [calibrate(x, y, fit), calibrate(x, y, fit & hard)]
    z = scores(f, models)
    safe = sustained(f)
    candidates = []
    # Métodos de consenso y logísticos. Comprobar también los controles
    # históricos de ajuste, incluyendo las detenciones indistinguibles.
    for w in [
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1],
        [0.5, 0, 0.5, 0],
        [0.5, 0, 0, 0.5],
        [0.25] * 4,
        [0.35, 0.35, 0.15, 0.15],
    ]:
        score = z @ np.array(w)
        controls = safe & ~y
        cut = float(score[controls].max() + 0.08 * np.std(score[~fit]))
        a = safe & (score > cut)
        r = summary(data, a)
        candidates.append(
            dict(
                weights=w,
                cut=cut,
                result=r,
                maxControl=float(score[controls].max()),
                nControl=int(controls.sum()),
            )
        )

    def objective(c):
        r = c["result"]
        return (
            r["recent"]["valid"]
            + 2 * r["recentSlow"]["valid"]
            + 0.1 * r["all"]["valid"]
        )

    winner = max(candidates, key=objective)
    policy = dict(models=models, cut=winner["cut"], weights=winner["weights"])
    admit, _ = confirm(f, policy)
    assert not (admit & ~y).any()
    return policy, dict(
        initial=summary(data, safe), candidates=candidates, choice=winner
    )
