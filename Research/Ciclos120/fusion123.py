"""Reloj, riesgo de ausencia de cruce y calidad temporal entrenados por separado."""

import numpy as np
from r117.riesgo import fit, predict
from evidencia108 import sigmoid

MODES = ["clocks", "pooled", "shuffled", "frame", "zones"]
AXIS = 0.5 + 0.25 * np.arange(38)


def spatial(c, s, mode):
    c = c.reshape(len(c), 38, 13, 3)
    s = s.reshape(c.shape)
    if mode == "pooled":
        c = np.broadcast_to(c.mean(2, keepdims=True), c.shape)
        s = np.broadcast_to(s.mean(2, keepdims=True), s.shape)
    elif mode == "shuffled":
        # La misma permutación reproducible por instante para todas las tomas.
        perm = np.random.default_rng(123).random((38, 13)).argsort(1)
        c = c[:, np.arange(38)[:, None], perm]
        s = s[:, np.arange(38)[:, None], perm]
    elif mode == "frame":
        c = np.broadcast_to(c[:, -1:], c.shape)
        s = np.broadcast_to(s[:, -1:], s.shape)
    init = c[:, :2].mean(1)
    norm = np.sum(init**2, axis=2)
    projected = (c * init[:, None]).sum(3) / (norm[:, None] + 0.04)
    depth = projected.mean(2)
    magnitude = np.linalg.norm(c, axis=3)
    change = projected[:, -4:].mean(1) - projected[:, -9:-5].mean(1)
    last = projected[:, -3:].mean(1)
    residue = c[:, -3:].mean(1)
    # La media espacial y la escala no se tratan como trece votos independientes.
    relative = (s[:, -4:].mean(1) ** 2).sum(2) ** 0.5 / np.sqrt(norm + 0.04)
    return np.column_stack(
        [
            init.mean(1),
            init.std(1),
            residue.mean(1),
            residue.std(1),
            norm.mean(1),
            norm.std(1),
            s[:, -4:].mean((1, 2)),
            relative.mean(1),
            relative.std(1),
            magnitude[:, -4:].mean((1, 2)),
            magnitude[:, -4:].std((1, 2)),
            depth[:, -1],
            depth[:, -4:].mean(1),
            depth[:, -8:].std(1),
            change.mean(1),
            change.std(1),
            change[:, 0],
            change[:, :5].mean(1) - change[:, 5:].mean(1),
            last.std(1),
            last[:, 0] - last.mean(1),
            last[:, :5].mean(1) - last[:, 5:].mean(1),
            np.abs(last[:, 5:9] - last[:, 9:]).mean(1),
            np.abs(change[:, 5:9] - change[:, 9:]).mean(1),
            (last < 0.10).mean(1),
            (change < -0.02).mean(1),
            np.mean(np.abs(np.diff(projected[:, -5:], axis=1)), axis=(1, 2)),
            np.mean(np.abs(np.diff(c[:, -5:], axis=1)), axis=(1, 2, 3)),
        ]
    )


def inputs(p, u, mode):
    assert mode in MODES
    votes = u["vote"]
    pdf = u["distribution"][:, :38]
    local = pdf / np.maximum(pdf.sum(1, keepdims=True), 1e-8)
    # Máxima masa próxima a medio segundo, también cuando el modo es tardío.
    window = (np.abs(AXIS[:, None] - AXIS) < 0.5).astype("f")
    scores = local @ window
    peak = AXIS[scores.argmax(1)]
    candidates = np.column_stack(
        [
            p["v"][:, :4],
            *[
                p[f"n{j}_{h}"]
                for j in (110, 111, 116)
                for h in ["late", "peak", "center", "median"]
            ],
            u["direct"],
            u["expected"],
            peak,
            u["peak"],
        ]
    )
    seed = np.median(
        np.column_stack(
            [
                p["v"][:, 1],
                p["n110_late"],
                p["n111_late"],
                p["n111_peak"],
                p["n116_late"],
                u["direct"].mean(1),
                u["direct"][:, 2:].mean(1),
                u["expected"].mean(1),
                peak,
            ]
        ),
        1,
    )
    delta = (candidates - seed[:, None]).clip(-2.5, 2.5)
    timing = np.column_stack(
        [seed, delta, abs(delta), delta * np.clip((seed[:, None] - 5) * 0.5, -1, 1)]
    )
    old = np.column_stack(
        [
            p[f"n{j}_{h}"]
            for j in (110, 111, 116)
            for h in [
                "safe",
                "support",
                "near",
                "tail",
                "stable",
                "width",
                "spread",
                "noise",
                "bound",
                "vote",
            ]
        ]
    )
    d = u["deficit"]
    slopes = d[:, -4:].mean(1) - d[:, -9:-5].mean(1)
    cut = np.column_stack(
        [
            votes,
            u["mass"],
            u["logit"],
            u["odds"],
            u["crossStd"],
            u["voteStd"],
            u["noise"],
            u["width"],
            u["spread"],
            u["scatter"],
            scores.max(1),
            u["curve"][:, -5:].mean(1),
            d[:, 0],
            d[:, -1],
            d[:, -4:].mean(1),
            slopes,
            abs(slopes),
            u["dspread"][:, -4:].mean(1),
            u["timing"].std(1),
            p["n110_quality"],
            p["v"][:, 7:],
        ]
    )
    region = (
        spatial(u["rgb"], u["scale"], mode)
        if mode != "clocks"
        else np.empty((len(seed), 0))
    )
    x = np.column_stack([timing, old, cut, region]).astype(float)
    bias = np.column_stack(
        [timing, d[:, -1], slopes, u["width"], u["scatter"], region]
    ).astype(float)
    assert np.isfinite(x).all()
    return seed, x, bias


def train(x, b, seed, t, ok):
    # El signo de la corrección se estima sólo en cruces observables.
    bias = fit(b[ok], (t - seed)[ok].clip(-2, 2), False)
    slow = ok & (seed >= 4.5)
    late = fit(b[slow], (t - seed)[slow].clip(-2, 2), False)
    return dict(
        bias=bias,
        late=late,
        cross=fit(x, ok.astype(float), True),
        exact=fit(x[ok], (abs(t[ok] - seed[ok]) < 0.5).astype(float), True),
    )


def probabilities(models, seed, x, b):
    def pred(name, features):
        return np.mean([predict(features, p[name]) for p in models], axis=0)

    mix = np.clip((seed - 4.5) / 1.5, 0, 1)
    std = pred("bias", b).clip(-0.55, 0.55)
    late = pred("late", b).clip(-0.55, 0.55)
    date = seed + std * (1 - mix) + late * mix
    return dict(
        base=seed,
        when=date,
        cross=pred("cross", x),
        quality=pred("exact", x),
        general=seed + std,
    )
