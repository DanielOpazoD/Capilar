"""Contrastes pareados en 143. El lector ve cada toma sin etiquetas ni metadatos."""

import argparse
import json
import sys
from itertools import permutations
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from inferir258 import detalle
from comprobar import HERE, read, sha

SEED = 258055
NBOOT = 4096


def interval(d, draws):
    """Remuestreo de manos completas. Siempre la misma extracción para ambos brazos."""
    assert d.ndim == 1 and d.size == draws.shape[1]
    low, high = np.quantile(d[draws].mean(1), [0.025, 0.975])
    return [float(d.mean()), float(low), float(high)]


def forecast(x):
    z = detalle(x)
    p = z[:, :, :38]
    cross = p.sum(-1)
    t = (p @ (np.arange(38) * 0.25 + 0.375)) / np.maximum(cross, 1e-20)
    assert (cross > 1e-20).all()
    return np.stack([t, cross, z[:, :, 41]], -1)


def summarize(z, y):
    time, prob, halt = z.T
    event = y[:, 0] > 0
    high = prob > 0.9
    good = abs(time - y[:, 1]) < 0.5
    delta = time[event] - y[event, 1]
    border = (y[:, 4] > 0) & (y[:, 5] > 0) & (y[:, -1] > 0.10) & (y[:, -1] <= 0.11)
    pair = np.flatnonzero(y[:, 2] >= 0)
    partner = y[pair, 2].astype(int)
    assert len(pair) == 480 and border.sum() == 284
    return dict(
        hits=int(good[event].sum()),
        mae=float(abs(delta).mean()),
        bias=float(delta.mean()),
        eventsHigh=int((event & high).sum()),
        hitsHigh=int((good & event & high).sum()),
        controlsHigh=int((~event & high).sum()),
        borderHigh=int((border & high).sum()),
        haltBrier=float(((halt - y[:, 4]) ** 2).mean()),
        brier=float(((prob - y[:, 0]) ** 2).mean()),
        ordered=int((prob[pair] > prob[partner] + 1e-6).sum()),
    )


def compare_time(z, y, ids):
    t = z[ids, 0]
    truth = y[ids, 1]
    assert np.array_equal(truth[:, :2], truth[:, 2:]) and np.all(
        truth[:, 0] < truth[:, 1]
    )
    change = truth[:, 1:2] - truth[:, 0:1]
    felt = t[:, 1::2] - t[:, ::2]
    return dict(
        hands=len(ids),
        ordered=int((felt > 0).sum()),
        recovered=float((felt.sum() / 2) / change.sum()),
        targetMean=float(change.mean()),
        meanError=float(abs(felt - change).mean()),
        reboundDrift=float(abs(t[:, :2] - t[:, 2:]).mean()),
    )


def intervention_predictions(x, indices, prediction):
    """Juego de tres bloques. Reemplaza centro, periferia y referencias por sus pares con movimiento."""
    source = indices[:, :4].flatten()
    moving = indices[:, 4:].flatten()
    blocks = np.zeros(92, dtype=np.uint8)
    blocks[:14] = 4
    blocks[14:34] = blocks[66:76] = 1
    blocks[34:66] = blocks[76:92] = 2
    assert (blocks > 0).all()
    views = {}
    for mask in range(8):
        if mask == 0:
            v = prediction[source]
        elif mask == 7:
            v = prediction[moving]
        else:
            profile = np.where((blocks & mask) != 0, x[moving], x[source])
            v = forecast(profile)
        # 96 manos × 2 condiciones ópticas × cruce o control × familia × salida.
        views[mask] = v.reshape(-1, 2, 2, 4, 3)
    # Valor marginal medio en los seis órdenes. No es evidencia de causalidad fisiológica.
    shapley = np.zeros((3, *views[0].shape), dtype=np.float64)
    for order in permutations(range(3)):
        mask = 0
        for j in order:
            after = mask | (1 << j)
            shapley[j] += (views[after] - views[mask]) / 6
            mask = after
    residual = abs(shapley.sum(0) - (views[7] - views[0])).max()
    assert residual < 1e-10
    return shapley, float(residual)


def regions(shape, family):
    result = {}
    for code, z in zip(("center", "rim", "references"), shape[:, :, :, :, family, :]):
        result[code] = dict(
            signedTime=float(z[:, :, 0, 0].mean()),
            absTime=float(abs(z[:, :, 0, 0]).mean()),
            absCross=float(abs(z[:, :, 0, 1]).mean()),
            absControl=float(abs(z[:, :, 1, 1]).mean()),
        )
    return result


def motion_metrics(z, y, ids):
    """Devuelve estadísticos por mano. Dos contrastes por mano, con y sin luz cambiante."""
    ordered = ids.reshape(-1, 2, 2, 2)
    target = y[ordered[:, 0, :, 0], 1]
    events = z[ordered[:, :, :, 0]]
    controls = z[ordered[:, :, :, 1]]
    t = events[..., 0]
    p = events[..., 1]
    q = controls[..., 1]
    error = abs(t - target[:, None, :])
    drift = t[:, 1] - t[:, 0]
    shift = abs(drift)
    slow = (target[:, 0] >= 6) & (target[:, 0] < 8)
    metrics = {
        "absoluteShift": shift.mean(1),
        "signedShift": drift.mean(1),
        "maeMoving": error[:, 1].mean(1),
        "maeStill": error[:, 0].mean(1),
        "hitMoving": (error[:, 1] < 0.5).mean(1),
        "hitStill": (error[:, 0] < 0.5).mean(1),
        "eventBrier": ((p[:, 1] - 1) ** 2).mean(1),
        "controlBrier": (q[:, 1] ** 2).mean(1),
        "incorrectHigh": (q[:, 1] > 0.90).mean(1),
        "pairedGap": (p[:, 1] - q[:, 1]).mean(1),
        "probShiftEvent": abs(p[:, 1] - p[:, 0]).mean(1),
        "probShiftControl": abs(q[:, 1] - q[:, 0]).mean(1),
    }
    high = q > 0.90
    result = dict(
        hands=len(ids),
        slow=int(slow.sum()),
        average={k: float(v.mean()) for k, v in metrics.items()},
        p95=float(np.quantile(shift, 0.95)),
        large=int((shift >= 0.5).sum()),
        ordered=int((p[:, 1] > q[:, 1] + 1e-6).sum()),
        highMoving=int(high[:, 1].sum()),
        highStill=int(high[:, 0].sum()),
        added=int((high[:, 1] & ~high[:, 0]).sum()),
        removed=int((high[:, 0] & ~high[:, 1]).sum()),
        hitsMoving=int((error[:, 1] < 0.5).sum()),
        hitsStill=int((error[:, 0] < 0.5).sum()),
        shiftByLight=shift.mean(0).tolist(),
        accurateHigh=int(((error[:, 1] < 0.5) & (p[:, 1] > 0.9)).sum()),
        joint=int(((error[:, 1] < 0.5) & (p[:, 1] > 0.9) & ~high[:, 1]).sum()),
    )
    return result, metrics


def evaluate(bank):
    manifest = read(HERE / "matrices.json")
    assert sha(bank) == manifest["input"]
    with np.load(bank, allow_pickle=False) as data:
        x = data["verifica_x"]
        y = data["verifica_label"]
    meta = read(HERE / "Manos.json")
    ids = np.array(meta["factorial"])
    pairs = np.array(meta["variants"])
    assert ids.shape == (96, 8) and pairs.shape == (95, 4)
    assert np.array_equal(y[ids[:, :4], 6:], y[ids[:, 4:], 6:])
    assert np.array_equal(y[ids[:, ::2], 2], ids[:, 1::2])
    prediction = forecast(x)
    shapley, residual = intervention_predictions(x, ids, prediction)
    draws = np.random.default_rng(SEED).integers(0, len(ids), (NBOOT, len(ids)))
    families = []
    per_hand = []
    for index in range(4):
        z = prediction[:, index]
        motion, metrics = motion_metrics(z, y, ids)
        per_hand.append(metrics)
        families.append(
            dict(
                family=index,
                raw=summarize(z, y),
                movement=motion,
                timing=compare_time(z, y, pairs),
                regions=regions(shapley, index),
            )
        )
    contrasts = {}
    for title, weights in {
        "invariance": [-0.5, 0.5, -0.5, 0.5],
        "regional": [-0.5, -0.5, 0.5, 0.5],
        "interaction": [1, -1, -1, 1],
        "invariantVsBasic": [-1, 1, 0, 0],
        "combinedVsRegional": [0, 0, -1, 1],
        "combinedVsBasic": [-1, 0, 0, 1],
    }.items():
        contrasts[title] = {
            key: interval(sum(w * m[key] for w, m in zip(weights, per_hand)), draws)
            for key in metrics
        }
    return dict(
        input=manifest["input"],
        script=sha(Path(__file__)),
        inference=sha(HERE.parent / "inferir258.py"),
        hands=sha(HERE / "Manos.json"),
        weights=[sha(HERE / f"pesos/{j}.npz") for j in range(8)],
        seed=SEED,
        bootstrap=NBOOT,
        shapleyResidual=residual,
        families=families,
        contrasts=contrasts,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--banco", type=Path, required=True)
    torch.set_num_threads(1)
    print(json.dumps(evaluate(ap.parse_args().banco), indent=2, allow_nan=False))
