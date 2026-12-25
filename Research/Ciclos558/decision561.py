"""Una estimación por archivo y por corte. La regla de abstención se ajusta exclusivamente en desarrollo."""

import json
from functools import lru_cache

import numpy as np
from decision556 import export, route

from paneles558 import HERE, WORK
from secuencia560 import CUTS


def together(group):
    blocks = []
    for cut in CUTS:
        with np.load(WORK / f"ev-{group}-{cut}.npz", allow_pickle=False) as f:
            blocks.append(dict(f))
    return {k: np.concatenate([a[k] for a in blocks]) for k in blocks[0]}


def time_features(e):
    f = e["forecast"]
    # Todos los predictores se obtienen del prefijo. Los de 556 se entrenaron para vídeos más cortos.
    x = [f, knee(f), e["meanForecast"] - f]
    for k in (
        "time0",
        "time1",
        "time2",
        "time3",
        "clock",
        "raw556",
        "ref_time",
        "red_time",
        "rg_time",
        "fal_time",
    ):
        x.append((e[k] - f).clip(-1.4, 1.4))
    x.extend(
        [
            e["sigma"],
            e["fraction"],
            e["speed"] * 10,
            e["shift4"],
            e["shift8"],
            e["lag"].clip(-1, 2),
            e["remaining"].clip(-3, 2),
            e["spreadForecast"],
        ]
    )
    return np.column_stack(x)


def knee(f):
    return np.maximum(f - 4.0, 0.0)


def fit_time(e, ids):
    x = time_features(e)
    y = e["y"] - e["forecast"]
    valid = ids & e["visible"] & e["tracked"] & e["anatomy"]
    # Compensar el número de observaciones de cada caso y el predominio de los rápidos.
    w = (1 + 1.5 * (e["y"] >= 5.5)) / (1 + (e["y"] <= 7) + (e["y"] <= 6))
    w = w * valid
    a = np.column_stack([np.ones(len(x)), x])
    beta = np.zeros(a.shape[1])
    for _ in range(8):
        ww = w / np.maximum(1, abs(y - a @ beta) / 0.35)
        q = (a * ww[:, None]).T
        beta = np.linalg.solve(q @ a + np.diag([0.2] + [25.0] * x.shape[1]), q @ y)
    return beta


def clock(e, beta):
    z = time_features(e)
    correction = (beta[0] + z @ beta[1:]).clip(-0.70, 0.70)
    # Peso continuo para el reloj corto. Los dos lectores deben indicar una recuperación rápida.
    u, f, p = e["clock"], e["forecast"], e["raw556"]
    fast = np.clip((3.3 - u) / 1.2, 0, 1) * np.clip((3.4 - p), 0, 1)
    long = 0.60 * (f + correction) + 0.40 * (f + u + e["red_time"]) / 3
    return fast * (u + p) * 0.50 + (1 - fast) * long


def evidence(e, t):
    # La lista es explícita para excluir semillas, duración real, identidad de panel y tipo de archivo.
    cols = [
        "event",
        "spread",
        "gap",
        "coherence",
        "noise",
        "dispersal",
        "opposite",
        "tail",
        "both",
        "flow",
        "mass",
        "zones",
        "bleach",
        "contact",
        "consistency",
        "blood",
        "cross",
        "due",
        "stall",
        "spreadForecast",
        "spreadCross",
        "sigma",
        "rangeForecast",
        "minCross",
        "fraction",
        "speed",
        "remaining",
        "lag",
        "gain4",
        "gain8",
        "shift2",
        "shift4",
        "shift8",
        "earlier2",
        "earlier4",
        "confirmation",
        "hit",
        "past2",
        "prior",
        "progress4",
        "hit556",
        "progress556",
        "err556",
    ]
    for j in range(4):
        cols.extend([f"cross{j}", f"stall{j}"])
    for j in ("ref", "red", "fal", "rg"):
        cols.extend(
            [
                j + "_" + f
                for f in ["odds", "wait", "amp", "noise", "rise", "slope", "err", "sd"]
            ]
        )
    for i in (1, 2):
        cols.extend(
            [
                f"d{i}_" + j
                for j in [
                    "core",
                    "advance",
                    "shaftSD",
                    "corrected",
                    "median",
                    "bothRise",
                ]
            ]
        )
    x = np.column_stack(
        [e[k] for k in cols]
        + [
            abs(e[k] - t)
            for k in ["clock", "red_time", "ref_time", "raw556", "time2", "time3"]
        ]
        + [e["end"] - t]
    )
    assert np.isfinite(x).all()
    return x.astype("f")


def safety(e, t):
    return (
        e["tracked"]
        & (e["contact"] > 0.58)
        & (e["zones"] >= 4)
        & (e["mass"] > 0.15)
        & (e["blood"] > 0.85)
        & (e["event"] > 0.65)
        & (t > 0.55)
        & (t < e["end"] - 0.12)
        & (e["cross"] > 0.35)
        & (e["stall"] < 0.50)
        & (e["spreadForecast"] < 0.65)
    )


def danger(e, t):
    return ~e["visible"] | ~e["anatomy"] | (abs(t - e["y"]) >= 0.5)


def train_confidence(e, t, fit):
    from sklearn.ensemble import ExtraTreesClassifier

    use = fit & (e["case"] != "nula")
    y = ~danger(e, t)
    forest = ExtraTreesClassifier(
        n_estimators=256,
        min_samples_leaf=6,
        max_depth=8,
        max_features=0.28,
        class_weight="balanced",
        n_jobs=3,
        random_state=561,
    )
    x = evidence(e, t)
    forest.fit(x[use], y[use])
    params = export(forest)
    np.testing.assert_allclose(
        route(x, params), forest.predict_proba(x)[:, 1], atol=1e-10
    )
    return params


def reliability(e, t, model):
    s = route(evidence(e, t), model)
    reliability_net = (
        0.48 * s
        + 0.22 * e["cross"]
        + 0.16 * e["due"]
        + 0.08 * (1 - e["stall"])
        + 0.06 * e["confirmation"]
    )
    # En un final reciente la persistencia de cambios locales es especialmente informativa.
    w = 0.45 * np.clip((t - 3.0) / 2.5, 0.0, 1.0)
    return (1.0 - w) * reliability_net + w * e["confirmation"]


def prefit():
    e = together("ajuste")
    fit = (e["seed"] - 1) // 4 % 2 == 0
    beta = fit_time(e, fit)
    t = clock(e, beta)
    forest = train_confidence(e, t, fit)
    return e, fit, t, beta, forest


def summary(e, t, score, subset):
    flags = safety(e, t) & subset
    bad = danger(e, t)
    top = float(max(score[flags & bad], default=0.0))
    healthy = flags & ~bad
    return dict(
        manos=len(np.unique(e["seed"][subset])),
        elegibles=int(flags.sum()),
        riesgo=int((flags & bad).sum()),
        maximoError=top,
        correctosPorEncima=int((healthy & (score > top)).sum()),
    )


def fit():
    assert not (HERE / "Sello562.json").exists()
    e, fold, t, beta, forest = prefit()
    s = reliability(e, t, forest)

    margin = together("margen")
    assert not set(margin["seed"]) & set(e["seed"])
    t2 = clock(margin, beta)
    s2 = reliability(margin, t2, forest)
    parts = []
    cut = []
    for long in [False, True]:
        known = (t >= 5.5) == long
        blocks = [summary(e, t, s, f & known) for f in (fold, ~fold)]
        blocks.append(summary(margin, t2, s2, (t2 >= 5.5) == long))
        parts.append(blocks)
        # Una regla, dos márgenes por el tiempo estimado (jamás el programado).
        cut.append(max(0.70, max(k["maximoError"] for k in blocks) + 0.015))
    with np.load(WORK / "nube2/banco562.npz", allow_pickle=False) as train:
        observed = train["entrena_label"][:, 1]
    cfg = dict(
        bloques=parts,
        corte=cut,
        coef=beta.tolist(),
        tiempoSolo=[
            float(np.median(observed[(observed > 0) & (observed <= c)])) for c in CUTS
        ],
    )
    for v, c, r in [(e, t, s), (margin, t2, s2)]:
        assert not np.any(
            safety(v, c) & danger(v, c) & (r > np.where(c >= 5.5, cut[1], cut[0]))
        )
    (HERE / "Ajuste561.json").write_text(
        json.dumps(cfg, indent=2, allow_nan=False) + "\n"
    )
    np.savez_compressed(HERE / "Voto561.npz", **forest)
    print(cfg["corte"], parts, flush=True)


@lru_cache(None)
def params():
    a = json.loads((HERE / "Ajuste561.json").read_text())
    with np.load(HERE / "Voto561.npz", allow_pickle=False) as f:
        return np.array(a["coef"]), dict(f), a["corte"], a["tiempoSolo"]


def decide(e):
    beta, forest, cut, time_only = params()
    t = clock(e, beta)
    score = reliability(e, t, forest)
    ok = safety(e, t)
    pass_gate = ok & (score > np.where(t >= 5.5, cut[1], cut[0]))
    reason = np.select(
        [pass_gate, ~e["tracked"], ~ok],
        ["confirmado", "tejido", "evidencia"],
        default="margen",
    )
    return dict(
        estimate=t,
        score=score,
        eligible=ok,
        pred=np.where(pass_gate, t, np.nan),
        reason=reason,
        elapsed=np.asarray(time_only)[np.rint(e["end"]).astype(int).clip(6, 8) - 6],
    )


if __name__ == "__main__":
    fit()
