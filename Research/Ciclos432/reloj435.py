"""Reloj y riesgo de cruce tardío condicionados a que exista recuperación."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Pesos435.npz"
FIELDS = (
    "median",
    "before",
    "p8",
    "anchored",
    "nearTime",
    "nearBand",
    "nearLate",
    "nearShort",
    "low",
    "high",
    "gap8",
    "gapEnd",
    "d8",
    "end",
    "double",
    "clockEffect",
    "speed",
    "anchorSD",
    "spread",
    "zoneVote",
    "zoneSD",
    "event",
    "weakEvent",
    "utility",
    "best",
    "scatter",
    "mass",
    "nearMass",
    "Plong",
    "Pshort",
    "slopeEnd",
    "longMin",
    "gapSD",
)
N_BASE = len(FIELDS) + 4


def features(x, prev):
    x = np.asarray(x)
    if x.shape != (len(prev), 38, 124) or not np.isfinite(x).all():
        raise ValueError("Se requieren perfiles finitos con 38 ventanas y 124 señales")
    rows = [row.get("conjunto", row) for row in prev]
    net = np.asarray([[row[k] for k in FIELDS] for row in rows], dtype=float).reshape(
        len(prev), len(FIELDS)
    )
    parts = [net, x[:, 0, 26:30]]
    for start in (36, 80):
        # Mediana entre trece puntos de una misma huella. Normalizar por el contraste visible inicial.
        source = x[:, :, start : start + 13].astype(float)
        profile = np.median(source, axis=2)
        scale = np.maximum(profile[:, :4].mean(1), 0.24)
        norm = profile / scale[:, None]
        falling = np.minimum(0, np.diff(norm, axis=1)).mean(1, keepdims=True)
        parts.extend(
            (
                norm.reshape(len(prev), 19, 2).mean(2)[:, 1::2],
                norm[:, -4:].mean(1, keepdims=True),
                norm[:, :4].mean(1, keepdims=True),
                falling,
            )
        )
    out = np.column_stack(parts)
    if not np.isfinite(out).all():
        raise ValueError("Lectura previa no finita")
    return out


def design(x, center, scale, interaction):
    z = ((x - center) / scale).clip(-3, 3)
    terms = [np.ones((len(x), 1)), z]
    if interaction:
        terms.append(z * (2 * x[:, FIELDS.index("double"), None] - 1))
    return np.column_stack(terms)


def readout(z, params):
    small = design(z[:, :N_BASE], params["center0"], params["scale0"], False)
    wide = design(z, params["center1"], params["scale1"], True)
    time = z[:, 0] + wide @ params["clock"]
    risk = np.zeros(len(z))
    for i, h in enumerate((small, wide)):
        eta = h @ params[f"late{i}"]
        risk += 0.5 / (1 + np.exp(-eta.clip(-30, 30)))
    # Corrección parcial con un reloj entrenado a ambos lados del corte.
    before = z[:, 1] + 0.6 * risk * (time - z[:, 1])
    # Puntuación de alerta con penalización doble si T90 ≥ 8 s.
    late = 1 / (1 + np.exp(-(small @ params["alert"]).clip(-30, 30)))
    return np.column_stack((time, late, before))


@lru_cache(maxsize=1)
def weights():
    with np.load(FILE, allow_pickle=False) as f:
        return dict(f)


def predict(x, prev):
    """Una toma por fila. Ninguna salida sirve para confirmar por sí sola el cruce."""
    values = readout(features(x, prev), weights())
    return [
        {"time": float(t), "late": float(p), "before": float(b)} for t, p, b in values
    ]


def logistic(h, t, sample, matrix):
    w = np.zeros(h.shape[1])
    for _ in range(9):
        p = 1 / (1 + np.exp(-(h @ w).clip(-30, 30)))
        a = sample * p * (1 - p)
        w -= np.linalg.solve(
            h.T @ (a[:, None] * h) + matrix,
            h.T @ (sample * (p - (t >= 8))) + matrix @ w,
        )
    return w


def fit(x, t):
    if (
        not np.isfinite(x).all()
        or not np.isfinite(t).all()
        or not np.all((t >= 2) & (t <= 8.5))
    ):
        raise ValueError("Ajustar solo en llegadas válidas del dominio previsto")
    out = {}
    band = np.digitize(t, [6, 7, 8])
    for i, (v, ridge) in enumerate(((x[:, :N_BASE], 100.0), (x, 400.0))):
        center = v.mean(0)
        scale = v.std(0).clip(0.01)
        out[f"center{i}"], out[f"scale{i}"] = center, scale
        h = design(v, center, scale, i == 1)
        matrix = np.eye(h.shape[1]) * ridge
        matrix[0, 0] = 0.0001
        # La primera cabeza iguala las bandas. La segunda conserva las frecuencias históricas.
        sample = np.ones(len(t))
        if not i:
            for cell in np.unique(band):
                mask = band == cell
                sample[mask] = len(t) / (np.unique(band).size * mask.sum())
        out[f"late{i}"] = logistic(h, t, sample, matrix)
        if not i:
            costs = 1.0 + (t >= 8)
            out["alert"] = logistic(h, t, costs / costs.mean(), 4 * matrix)
        if i:
            # Pérdida seudohuber para el residuo de tiempo. No truncar a ocho segundos.
            y = t - v[:, 0]
            beta = np.zeros(h.shape[1])
            for _ in range(5):
                robust = 1 / np.hypot(1, (y - h @ beta) / 0.4)
                beta = np.linalg.solve(
                    h.T @ (robust[:, None] * h) + matrix, h.T @ (robust * y)
                )
            out["clock"] = beta
    return out


def report(data, t, accepted, valid):
    out = {}
    for lab, mask in (
        ("all", valid),
        ("six", valid & (t >= 6) & (t < 7)),
        ("seven", valid & (t >= 7) & (t < 8)),
        ("late", valid & (t >= 8)),
        ("border", valid & (t >= 7.8) & (t <= 8.2)),
        ("accepted", valid & (t >= 7) & (t < 8) & accepted),
        ("abstained", valid & (t >= 7) & (t < 8) & ~accepted),
    ):
        if not mask.any():
            continue
        truth = t[mask]
        late = truth >= 8
        n = len(truth)
        y, p, z = data[mask].T
        out[lab] = {
            "n": n,
            "mae": float(abs(truth - y).mean()),
            "bias": float((y - truth).mean()),
            "brier": float(((p - late) ** 2).mean()),
            "lateCount": int(late.sum()),
            "lateAboveHalf": int((late & (p >= 0.5)).sum()),
            "earlyAboveHalf": int((~late & (p >= 0.5)).sum()),
            "lateBelowTenth": int((late & (p < 0.1)).sum()),
            "belowTenth": int((p < 0.1).sum()),
            "beforeMAE": float(abs(truth - z).mean()),
            "beforeHits": int(((abs(truth - z) < 0.5) & (z < 8) & ~late).sum()),
        }
    return out


def train():
    root = HERE.parents[1] / "build/ciclos432"
    with (root / "dev.jsonl").open() as f:
        rows = list(map(json.loads, f))
    banks = np.repeat([400, 406, 412, 418, 424, 430], 960)
    assert len(rows) == len(banks)
    t = np.array([r[0] or 0.0 for r in rows])
    seen = np.array([bool(r[1]["valid"]) for r in rows])
    hands = np.array([r[3] for r in rows])
    accepted = np.array([bool(r[4]["final"]) for r in rows])
    profiles = np.load(root / "screen.npy", mmap_mode="r")
    x = features(profiles, [r[11] for r in rows])
    with (root / "red.jsonl").open() as f:
        prev = list(map(json.loads, f))
    expected = np.array([[q["conjunto"][k] for k in FIELDS] for q in prev])
    np.testing.assert_allclose(x[:, : len(FIELDS)], expected)
    usable = (t >= 2) & (t <= 8.5) & seen & ~np.isin(banks, [406, 412])
    params = fit(x[usable], t[usable])
    predictions = np.empty((len(t), 3))
    summary = {}
    for bank in np.unique(banks):
        test = banks == bank
        keep = usable & ~test
        assert not set(hands[test]).intersection(hands[keep])
        held = fit(x[keep], t[keep]) if np.any(usable & test) else params
        predictions[test] = readout(x[test], held)
        summary[str(bank)] = {
            "used": int((usable & test).sum()),
            "hands": len(set(hands[keep])),
            "training": int(keep.sum()),
        }
    assert np.isfinite(predictions).all()
    with (root / "reloj435.jsonl").open("w") as stream:
        for time, late, before in predictions:
            stream.write(
                json.dumps(
                    {"time": time, "late": late, "before": before}, allow_nan=False
                )
                + "\n"
            )
    for bank, mask in [
        ("pooled", usable),
        *((str(i), usable & (banks == i)) for i in np.unique(banks[usable])),
    ]:
        row = summary.setdefault(bank, {})
        row["430"] = report(x[:, [0, 2, 1]], t, accepted, mask)
        row["435"] = report(predictions, t, accepted, mask)
    summary["n"] = int(usable.sum())
    summary["hands"] = len(set(hands[usable]))
    np.savez(FILE, **params)
    (HERE / "Reloj435.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    print(summary["n"], summary["hands"])


if __name__ == "__main__":
    train()
