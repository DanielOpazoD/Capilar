"""Estimación puntual del T90 bajo pérdidas asimétricas y restricción de seguridad."""

import numpy as np
from datos174 import CENTER
from decision177 import normalize, combine


def summary(p):
    # Condicionar solo el reloj, nunca la decisión de si cruzó.
    w = normalize(p[:, :38].astype(float))
    center = w @ CENTER
    sd = np.sqrt((w * (CENTER - center[:, None]) ** 2).sum(1))
    acc = w.cumsum(1)
    j = (acc < 0.5).sum(1)
    a = np.arange(len(w))
    median = CENTER[j] + 0.25 * ((0.5 - acc[a, j]) / w[a, j] + 0.5)
    series = np.lib.stride_tricks.sliding_window_view(w, 4, axis=1).sum(-1)
    k = series.argmax(1)
    mass = series[a, k]
    peak = CENTER[k] + 0.375
    return center, sd, median, peak, mass


def clocks(rows):
    # No alimentar T, mano, cámara, slot, duración de referencia ni causa simulada.
    return np.array(
        [
            [float((r.get(k) or {}).get("t90", 0)) for k in ("last", "prior154")]
            for r in rows
        ]
    ).T


def design(h, g, d, cal):
    post = combine(d, cal)
    f = d["f"][:, -1]
    n = d["n"][:, -1]
    old = d["old"]
    m = post[:, -1]
    nf, sf, mf, pf, hf = summary(f)
    nn, sn, mn, pn, hn = summary(n)
    no, so, mo, po, ho = summary(old)
    nm, sm, mm, pm, hm = summary(m)
    aux = d["residual"]
    hit = 1 - m[:, -1]
    residual = aux[:, -3:].mean(1)
    # Dos subproblemas. Alineamiento de la fecha y evidencia de un cruce.
    # Ningún voto multiplicado como fuente independiente.
    baseline = np.where(g > 0, g, np.where(h > 0, h, mm))
    dates = np.column_stack(
        [np.where(h > 0, h, baseline), nn, mn, pn, nf, mf, pf, no, mo, po, mm, pm]
    )
    dif = (dates - baseline[:, None]).clip(-1.35, 1.35)
    summary_x = np.column_stack(
        [
            hit,
            1 - f[:, -1],
            1 - old[:, -1],
            sn,
            sf,
            so,
            hn,
            hf,
            ho,
            d["unc"],
            d["spread"],
            d["sd"],
            residual,
            d["deficit"],
            d["sustain"],
            aux[:, -6] - residual,
        ]
    )
    progress = (np.tanh((baseline - 5) / 1.8))[:, None]
    raw = np.column_stack([dif, abs(dif), summary_x, progress, (h > 0), (g > 0)])
    full = np.column_stack([raw, dif * progress, summary_x * progress])
    # Calidad física, deriva y separación entre el registro previo y el revisado
    # durante el último segundo. La dispersión entre redes se mantiene explícita.
    disagree = abs(no - nf)
    early = 1 - post[:, -5, -1]
    p = h > 0
    strict = g > 0
    supporting = np.column_stack(
        [hit, 1 - n[:, -1], 1 - f[:, -1], 1 - old[:, -1], early, hn, hf, ho, hm]
    )
    optical = np.column_stack(
        [
            d["sd"],
            d["spread"],
            d["unc"],
            residual,
            d["deficit"],
            d["sustain"],
            disagree,
            sm,
        ]
    )
    return dict(
        raw=raw,
        full=full,
        baseline=baseline,
        strict=strict,
        prior=p,
        features=summary_x,
        posterior=m,
        when=mm,
        window=pm,
        support=supporting,
        optical=optical,
    )


def stack(records):
    return {k: np.concatenate([r[k] for r in records]) for k in records[0]}


def ridge_fit(a, t, penalty):
    active = np.isfinite(t) & (a["prior"] | a["strict"])
    y = (t[active] - a["baseline"][active]).clip(-1, 1)
    x = a["full"][active]
    center = x.mean(0)
    scale = x.std(0).clip(1e-5)
    xx = np.column_stack([np.ones(len(y)), ((x - center) / scale).clip(-4, 4)])
    lam = np.eye(xx.shape[1]) * penalty
    lam[0, 0] = 0
    # Estimación robusta de la mediana local, con prior gaussiano sobre las pendientes.
    weights = np.ones(len(y))
    for _ in range(6):
        beta = np.linalg.solve(
            xx.T @ (xx * weights[:, None]) + lam, xx.T @ (weights * y)
        )
        weights = 0.2 / np.maximum(abs(y - xx @ beta), 0.2)
    return dict(
        mean=center.tolist(), scale=scale.tolist(), beta=beta.tolist(), penalty=penalty
    )


def prediction(a, model):
    xx = ((a["full"] - model["mean"]) / model["scale"]).clip(-4, 4)
    corr = np.column_stack([np.ones(len(xx)), xx]) @ model["beta"]
    return np.clip(a["baseline"] + corr.clip(-0.55, 0.55), 0.5, 9.75)


def times(a, model):
    y = prediction(a, model)
    # Sin un reloj de referencia, usar la distribución directamente.
    return np.where(a["prior"] | a["strict"], y, (a["when"] + a["window"]) * 0.5)


def counts(t, admit, date):
    positive = np.isfinite(t)
    valid = admit & positive
    err = abs(t[valid] - date[valid])
    return dict(
        valid=int(valid.sum()),
        fp=int((admit & ~positive).sum()),
        hit=int((err < 0.5).sum()),
        large=int((err >= 1).sum()),
        mae=float(err.mean()) if len(err) else None,
    )


def decide(a, model):
    """Revisión al completar la observación. El filtro temporal temprano se audita aparte."""
    p, n, f, o, early, hn, hf, ho, hm = a["support"].T
    sd, spread, u, residual, deficit, sustain, gap, sm = a["optical"].T
    # Combinación de riesgo físico, persistencia de 170 y reconstrucción temporal.
    optical = (sd < 0.026) & (sustain > 0.0)
    trusted = a["strict"] | (a["prior"] & (hf > 0.50))
    # La reserva de respaldo externo se comprueba incluso si no se admite un reloj histórico.
    independent = (f > 0.90) & (o > 0.92) & (gap < 0.5) & (hf > 0.70) & (p > 0.80)
    # También se admite una ventana concentrada en ambas reconstrucciones.
    independent |= (o > 0.87) & (p > 0.90) & (n > 0.85) & (hf > 0.70) & (hm > 0.70)
    confirm = optical & (trusted | independent)
    t = times(a, model)
    return (
        confirm,
        t,
        dict(
            optical=optical,
            primary=trusted,
            extension=independent & ~trusted,
            crossing=p,
            conditional=hm,
        ),
    )


def interval(a):
    # Cuantiles condicionales a un cruce dentro del horizonte, sin sustituir la masa censurada.
    c = normalize(a["posterior"][:, :38]).cumsum(1)
    lo = np.maximum(0, CENTER[(c < 0.05).sum(1)] - 0.125)
    hi = CENTER[(c < 0.95).sum(1)] + 0.125
    return lo, hi
