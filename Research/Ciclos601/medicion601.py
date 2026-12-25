"""La referencia de tiempo pertenece exclusivamente al examen, nunca al lector."""

import numpy as np

MARGIN = 0.50
FRACTION = 0.10
END = 8.0
NEAR = END * (1 - FRACTION)


def metrics(truth, estimate):
    y, t = np.broadcast_arrays(np.asarray(truth, float), np.asarray(estimate, float))
    if not (
        np.isfinite(y).all()
        and np.isfinite(t).all()
        and (y > 0).all()
        and (y <= END).all()
        and (t > 0).all()
        and (t <= END).all()
    ):
        raise ValueError(
            "Se necesitan un T90 de referencia y una cifra, ambos en (0,8] s"
        )
    delta = t - y
    error = abs(delta)
    bound = np.maximum(MARGIN, FRACTION * y)
    loss = error**2 / (bound**2 + error**2)
    # Mantener intacto el comparador histórico. Tratar como igualdad las
    # diferencias de redondeo menores de 1 ps en la nueva rama proporcional.
    strict = error < MARGIN
    return {
        "sesgo_s": delta,
        "error_s": error,
        "margen_s": bound,
        "estricto": strict,
        "flexible": strict | (error < bound - 1e-12),
        "perdida": loss,
        "credito": 1 - loss,
    }


def scalar(reference, estimate):
    return {k: v.item() for k, v in metrics(reference, estimate).items()}


def summarize(y, t):
    n = len(y)
    sel = np.isfinite(t)
    a = metrics(y[sel], t[sel])

    def mean(v):
        return float(np.mean(v)) if v.size else None

    return {
        "n": n,
        "cifras": int(sel.sum()),
        "sinCifra": int(n - sel.sum()),
        "estricto": int(a["estricto"].sum()),
        "flexible": int(a["flexible"].sum()),
        "mae": mean(a["error_s"]),
        "sesgo": mean(a["sesgo_s"]),
        "sd": float(np.std(a["sesgo_s"])) if sel.any() else None,
        "p90": float(np.quantile(a["error_s"], 0.90)) if sel.any() else None,
        "creditoMedidas": mean(a["credito"] * 100),
        "creditoTotal": float(100 * a["credito"].sum() / n) if n else None,
    }


def reliability(prob, objective):
    p = np.asarray(prob, float)
    y = np.asarray(objective, float)
    if (
        p.shape != y.shape
        or p.ndim != 1
        or not np.isfinite(p).all()
        or np.any((p < 0) | (p > 1))
        or not np.isin(y, [0.0, 1.0]).all()
    ):
        raise ValueError("Serie de probabilidades inválida")
    if not len(y):
        return None
    bins = []
    gap = 0.0
    bucket = np.minimum(9, np.floor(10 * p).astype(int))
    for k in range(10):
        m = bucket == k
        if not m.any():
            continue
        observed = float(y[m].mean())
        pred = float(p[m].mean())
        bins.append(
            {
                "desde": k / 10,
                "n": int(m.sum()),
                "predicha": pred,
                "observada": observed,
            }
        )
        gap += abs(pred - observed) * m.sum()
    return {
        "n": len(y),
        "observada": float(y.mean()),
        "predicha": float(p.mean()),
        "brier": float(np.mean((p - y) ** 2)),
        "ece": float(gap / len(y)),
        "grupos": bins,
    }


def calibration(probs, raw, target, valid, d):
    if probs.shape != (len(d), 4) or np.any(np.isfinite(d) & ~valid):
        raise ValueError("Predicción incompatible con la señal")
    np.testing.assert_allclose(probs[valid].sum(1), 1, atol=1e-6)
    results = {}
    for group, mask in [("validas", valid), ("emitidas", valid & np.isfinite(d))]:
        results[group] = {
            "tejido": reliability(1 - probs[mask, 3], target[mask] != 3),
            "cruce": reliability(probs[mask, 0], target[mask] == 0),
            "apoyoOriginal": reliability(
                np.clip(raw[mask], 0.0, 1.0), target[mask] == 0
            ),
            "parcial": reliability(probs[mask, 1], target[mask] == 1),
            "tardio": reliability(probs[mask, 2], target[mask] == 2),
        }
    return results


def report(rows, d):
    y = np.array([r["verdad"] or 0 for r in rows], float)
    d = np.asarray(d, float)
    pos = y > 0
    late = np.array([r["caso"] == "pendiente" for r in rows])
    if (
        y.shape != d.shape
        or not np.isfinite(y).all()
        or np.any((y < 0) | (y > END))
        or np.isinf(d).any()
        or np.any((d <= 0) | (d > END))
        or (pos & late).any()
    ):
        raise ValueError("Decisión o referencia inválida")
    neg = ~pos & ~late
    emit = np.isfinite(d)
    stats = {
        k: summarize(y[m], d[m])
        for k, m in [
            ("todas", pos),
            ("rapidas", pos & (y < 3)),
            ("medias", (y >= 3) & (y < 6)),
            ("lentas", y >= 6),
            ("limite", y >= 7.5),
        ]
    }
    r = np.array([a.get("tardio") or np.nan for a in rows])
    if np.any(np.isfinite(r) & ((r <= END) | ~late)):
        raise ValueError("Cruce tardío incompatible")
    observed = late & np.isfinite(r) & emit
    return {
        "tramos": stats,
        "controles": int(neg.sum()),
        "fp": int((neg & emit).sum()),
        "tardios": int(late.sum()),
        "anticipa": int((late & emit).sum()),
        "anticipaConReferencia": int(observed.sum()),
        "adelantoMenor05": int((observed & (r - d < MARGIN)).sum()),
        "cerca8": int((d >= NEAR).sum()),
        "fpCerca8": int(((d >= NEAR) & neg).sum()),
        "anticipaCerca8": int(((d >= NEAR) & late).sum()),
    }
