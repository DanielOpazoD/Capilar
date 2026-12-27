"""Análisis pareado del déficit canónico y el riesgo de equivocarse en dos vistas de una mano."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from inferir282 import completa, detalle, marcadores
from train282 import marker_targets
from comprobar import HERE, read, sha

SEED = 282071
REPEATS = 4096


def linear_forecast(z):
    pmf = z[:, :38]
    cross = pmf.sum(1)
    assert np.all((cross > 1e-20) & (cross < 1 + 2e-6))
    return cross, (pmf @ (np.arange(38) * 0.25 + 0.375)) / cross


def flags(z, y):
    p, t = linear_forecast(z)
    high = p > 0.9
    events = y[:, 0] > 0
    return high & ~events, high & events, high & events & (abs(t - y[:, 1]) < 0.5)


def changes(reference, current):
    return dict(
        added=int((~reference & current).sum()),
        removed=int((reference & ~current).sum()),
        shared=int((reference & current).sum()),
    )


def clock(z, y, base):
    p, t = linear_forecast(z)
    event = y[:, 0] > 0
    delta = abs(t - y[:, 1])
    hits = delta < 0.5
    slow = (y[:, 1] >= 6) & (y[:, 1] < 8) & event
    near = (y[:, 4] > 0) & (y[:, 43] >= 0.1001) & (y[:, 43] <= 0.12) & (y[:, 5] > 0)
    high = flags(z, y)
    old = flags(base, y)
    original = read(HERE / "Referencia.json")["reference"][0]
    previous = {
        key: np.unpackbits(np.frombuffer(bytes.fromhex(mask), dtype=np.uint8))[:len(y)].astype(bool)
        for key, mask in original["masks"].items()
    }
    pos = np.flatnonzero(y[:, 2] >= 0)
    neg = y[pos, 2].astype(int)
    gap = p[pos] - p[neg]
    assert len(pos) == 480 and len(np.unique(neg)) == 480
    return dict(
        mae=float(delta[event].mean()),
        hits=int(hits[event].sum()),
        slowMAE=float(delta[slow].mean()),
        slowHits=int(hits[slow].sum()),
        brier=float(((p - event) ** 2).mean()),
        haltBrier=float(((z[:, 41] - y[:, 4]) ** 2).mean()),
        ordered=int((gap > 1e-6).sum()),
        controls=int(high[0].sum()),
        events=int(high[1].sum()),
        correct=int(high[2].sum()),
        near=int(near.sum()),
        nearHigh=int((high[0] & near).sum()),
        controls99=int(((p > 0.99) & ~event).sum()),
        original={
            k: changes(previous[k], b)
            for k, b in zip(("controls", "events", "correct"), high)
        },
        transition={
            k: changes(a, b)
            for k, a, b in zip(("controls", "events", "correct"), old, high)
        },
    )


def curve_score(fields, y):
    pred, sigma, p = fields.transpose(2, 0, 1)
    actual = y[:, 6:44]
    valid = np.broadcast_to(y[:, 5:6] > 0, p.shape)
    error = pred - actual
    cover = abs(error) <= 1.281551566 * sigma
    brier = (p - (actual <= 0.1)) ** 2
    normal = 0.5 * (error / sigma) ** 2 + np.log(sigma)

    def report(mask):
        return dict(
            n=int(mask.sum()),
            bias=float(error[mask].mean()),
            mae=float(abs(error[mask]).mean()),
            brier=float(brier[mask].mean()),
            sd=float(sigma[mask].mean()),
            coverage=float(cover[mask].mean()),
            logscore=float(normal[mask].mean()),
        )

    return dict(
        all=report(valid),
        band=report(valid & (actual >= 0.02) & (actual <= 0.20)),
        edge=report(valid & (actual >= 0.08) & (actual <= 0.12)),
        tail=report(valid & (np.arange(38) >= 33)),
        early=report(valid & (np.arange(38) < 12)),
    )


def area(scores, truth):
    positive = scores[truth]
    negative = scores[~truth]
    if not (len(positive) and len(negative)):
        return None
    diff = positive[:, None] - negative[None, :]
    return float((diff > 0).mean() + 0.5 * (diff == 0).mean())


def score_risk(scores, errors, tolerance):
    # Las dos primeras dimensiones identifican mano y contraste. La última identifica la vista.
    assert scores.shape == errors.shape and scores.shape[-1] == 2
    category = (errors > tolerance).astype(int) - (errors < -tolerance).astype(int)
    truth = (category[..., 0] == category[..., 1]) & (category[..., 0] != 0)
    repeated = np.repeat(truth[..., None], 2, axis=-1)
    p = scores.flatten()
    target = repeated.flatten()
    order = np.argsort(p, kind="stable")
    grouped = []
    for ix in np.array_split(order, 4):
        grouped.append(
            dict(n=len(ix), mean=float(p[ix].mean()), observed=float(target[ix].mean()))
        )
    # Marginal por tipo de vista y contraste. La frecuencia conjunta de referencia
    # es la que se obtendría si los errores fueran independientes entre vistas.
    chance = sum((category == s).mean(0).prod(-1) for s in [-1, 1])
    brier = (scores - repeated) ** 2
    return dict(
        n=int(truth.size),
        shared=int(truth.sum()),
        observed=float(truth.mean()),
        independent=float(chance.mean()),
        mean=float(scores.mean()),
        brier=float(brier.mean()),
        constant=float(truth.var()),
        auc=area(p, target),
        quartiles=grouped,
    ), brier.reshape(len(scores), -1).mean(1)


def separation(mu, markers, x, y):
    """Diagnóstico pareado sobre 480 recuperaciones con su control."""
    pos = np.flatnonzero(y[:, 2] >= 0)
    neg = y[pos, 2].astype(int)
    truth = y[neg, 6:44] - y[pos, 6:44]
    gap = mu[neg] - mu[pos]
    assert np.all(y[pos, 5] > 0) and np.all(y[neg, 5] > 0)
    distinct = np.maximum.accumulate((x[pos] != x[neg]).any(-1), axis=1)
    difference = abs(truth) > 1e-5
    assert np.all(truth[difference] > 0)
    active = difference & distinct
    invisible = difference & ~distinct
    assert np.all(active.any(1)) and np.all((~difference).any(1))
    front = (np.cumsum(active, axis=1) <= 4) & active
    target = (y[neg, 6:44] > 0.10) & (y[neg, 6:44] <= 0.12)
    # Los marcadores no deben distinguir entradas idénticas hasta la ventana actual.
    marker_gap = markers[pos] - markers[neg]
    assert abs(marker_gap[~distinct]).max() < 2e-6

    def block(mask):
        d = gap[mask]
        g = truth[mask]
        return dict(
            windows=int(mask.sum()),
            pairs=int(mask.any(1).sum()),
            actual=float(g.mean()),
            predicted=float(d.mean()),
            mae=float(abs(g - d).mean()),
            recovered=float(d.sum() / g.sum()) if g.min() > 1e-5 else None,
            ordered=float((d > 1e-6).mean()),
            reachedGap=float(marker_gap[:, :, 0][mask].mean()),
        )
    return dict(
        before=block(~difference),
        hidden=block(invisible),
        active=block(active),
        firstSecond=block(front),
        difficult=block(active & target),
        markerPrefixError=float(abs(marker_gap[~distinct]).max()),
    )


def marker_report(markers, y):
    axis = torch.arange(38) * 0.25 + 0.5
    targets = marker_targets(axis, torch.as_tensor(y, dtype=torch.float32)).numpy()
    rows = {}
    for i, key in enumerate(("reached", "recent", "stable")):
        truth = targets[:, :, i]
        scores = markers[:, :, i]
        if i == 2:
            truth = truth[y[:, 5] > 0]
            scores = scores[y[:, 5] > 0]
        # Comparación con un oráculo que sabe solo la prevalencia en ese instante.
        rows[key] = dict(
            n=int(truth.size),
            positive=int(truth.sum()),
            mean=float(scores.mean()),
            brier=float(((scores - truth)**2).mean()),
            timeOnly=float(truth.astype(float).var(0).mean()),
        )
    return rows


def twins(z, fields, risk, y, rows):
    p, t = linear_forecast(z)
    mu, sigma, probability = fields.transpose(2, 0, 1)
    truth = y[:, 6:44]
    error = mu - truth
    event = rows[:, ::2]
    controls = rows[:, 1::2]
    assert np.all(y[event, 0] > 0) and not y[controls, 0].any()
    # limpio frente a ambos, luz frente a movimiento. El control conserva la misma trayectoria que su segunda vista.
    ordered = np.stack([rows[:, :4], rows[:, [6, 7, 4, 5]]], axis=-1)
    assert np.array_equal(y[ordered[:, :, 0], 44], ordered[:, :, 1])
    assert np.array_equal(truth[ordered[:, :, 0]], truth[ordered[:, :, 1]])
    valid = ordered[:, ::2]
    date, db = score_risk(risk[valid, 0], t[valid] - y[valid, 1], 0.5)
    state, sb = score_risk(
        risk[ordered, 1], (p[ordered] > 0.5).astype(float) - y[ordered, 0], 0.5
    )
    tail, tb = score_risk(risk[ordered, 2], error[ordered][:, :, :, -5:].mean(-1), 0.02)
    gap = p[event] - p[controls]
    diff = mu[ordered[:, :, 0]] - mu[ordered[:, :, 1]]
    time_move = t[event[:, 2:]] - t[event[:, :2]]
    dist = abs(t[event] - y[event, 1])
    brier = (probability[rows] - (truth[rows] <= 0.1)) ** 2
    # Cada mano pesa igual, independientemente del número de ventanas distinguibles.
    target = truth[controls] - truth[event]
    pred = mu[controls] - mu[event]
    unequal = abs(target) > 1e-5
    assert np.all(unequal.any(2)) and np.all((~unequal).any(2))
    band = (truth[rows] >= 0.02) & (truth[rows] <= 0.20)
    midpoint = (error[event] + error[controls]) / 2
    half = (error[controls] - error[event]) / 2
    assert np.all(band.any((1, 2)))
    hand = dict(
        commonMSE=np.mean(midpoint**2, where=unequal, axis=(1, 2)),
        differentialMSE=np.mean(half**2, where=unequal, axis=(1, 2)),
        levelMAE=np.mean(abs(error[rows]), where=band, axis=(1, 2)),
        levelBias=np.mean(error[rows], where=band, axis=(1, 2)),
        lateMAE=np.mean(abs(target - pred), where=unequal, axis=(1, 2)),
        earlyGap=np.mean(abs(pred), where=~unequal, axis=(1, 2)),
        recovered=(pred * unequal).sum((1, 2)) / (target * unequal).sum((1, 2)),
        absoluteError=abs(error[rows]).mean((1, 2)),
        brier=brier.mean((1, 2)),
        meanDifference=abs(diff).mean((1, 2)),
        motionShift=abs(time_move).mean(1),
        mae=dist.mean(1),
        gap=gap.mean(1),
        dateRisk=db,
        stateRisk=sb,
        tailRisk=tb,
        coverage=(abs(error[rows]) <= 1.281551566 * sigma[rows]).mean((1, 2)),
    )
    return dict(
        hands=len(rows),
        ordered=int((gap > 1e-6).sum()),
        hits=int((dist < 0.5).sum()),
        average={k: float(v.mean()) for k, v in hand.items()},
        date=date,
        state=state,
        tail=tail,
    ), hand


def contrasts(by_hand):
    draws = np.random.default_rng(SEED).integers(0, 96, (REPEATS, 96))
    effects = {}
    for key, w in {
        "midpoint": [-0.5, 0.5, -0.5, 0.5],
        "absolute": [-0.5, -0.5, 0.5, 0.5],
        "interaction": [1, -1, -1, 1],
        "combined": [-1, 0, 0, 1],
    }.items():
        block = {}
        for metric in by_hand[0]:
            delta = sum(weight * row[metric] for weight, row in zip(w, by_hand))
            lo, hi = np.quantile(delta[draws].mean(1), [0.025, 0.975])
            block[metric] = [float(delta.mean()), float(lo), float(hi)]
        effects[key] = block
    return effects


def evaluate(bank):
    matrix = read(HERE / "matrices.json")
    assert matrix["input"] == sha(bank)
    with np.load(bank, allow_pickle=False) as f:
        x, y = f["verifica_x"], f["verifica_label"].astype(float)
    rows = np.flatnonzero(y[:, 44] >= 0).reshape(-1, 8)
    assert rows.shape == (96, 8) and np.array_equal(y[rows[:, ::2], 2], rows[:, 1::2])
    assert np.all((6 <= y[rows[:, 0], 1]) & (y[rows[:, 0], 1] < 8))
    z, curves, risk, markers = completa(x)
    assert markers.shape == (1915, 4, 38, 3)
    assert np.all((markers >= 0) & (markers <= 1))
    suffix = x[:80].copy()
    suffix[:, 19:] = suffix[:, 19:][:, ::-1].copy()
    altered = marcadores(suffix)
    np.testing.assert_allclose(altered[:, :, :19], markers[:80, :, :19], atol=1e-6)
    assert (
        z.shape == (1915, 4, 158)
        and risk.shape == (1915, 4, 3)
        and curves.shape == (1915, 4, 38, 3)
    )
    np.testing.assert_allclose(z[:, :, 43:156:3], curves[:, :, :, 0], atol=2e-6)
    np.testing.assert_allclose(z[:80], detalle(x[:80]), rtol=1e-6, atol=1e-6)
    assert np.min(curves[..., 1]) > 0 and np.all(
        (curves[..., 2] >= 0) & (curves[..., 2] <= 1)
    )
    assert np.all((risk >= 0) & (risk <= 1))
    results = []
    values = []
    for j in range(4):
        metrics, row = twins(z[:, j], curves[:, j], risk[:, j], y, rows)
        results.append(
            dict(
                family=j,
                clock=clock(z[:, j], y, z[:, 0]),
                curve=curve_score(curves[:, j], y),
                separation=separation(curves[:, j, :, 0], markers[:, j], x, y),
                markers=marker_report(markers[:, j], y),
                twins=metrics,
            )
        )
        values.append(row)
    return dict(
        input=matrix["input"],
        source=sha(Path(__file__)),
        baseline=sha(HERE / "Referencia.json"),
        inference=sha(HERE.parent / "inferir282.py"),
        scores=results,
        seed=SEED,
        bootstrap=REPEATS,
        effects=contrasts(values),
        weights=[sha(HERE / f"pesos/{i}.npz") for i in range(8)],
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--banco", type=Path, required=True)
    torch.set_num_threads(1)
    print(json.dumps(evaluate(ap.parse_args().banco), indent=2, allow_nan=False))
