"""Selector robusto de dos relojes. Las 50 identidades del archivo son desarrollo."""

import json
from collections import Counter

import numpy as np

from banco348 import HERE
from perfiles349 import features
from politica351 import eligible, evidence, integrate, prior, supported, vector, weight
from red350 import ensemble


def fit(rows, ridge):
    if isinstance(ridge, str):
        return {"fixed": float(ridge)}
    # Estimar cuánto del desacuerdo debe incorporarse. Una mano tiene el mismo peso total.
    ids = Counter(h for h, _, _, _ in rows)
    w = np.array([1 / ids[h] for h, *_ in rows])
    w = w / w.mean()
    x = np.stack([vector(b, n) for _, b, n, _ in rows])
    avg = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x - avg) ** 2, axis=0, weights=w)).clip(0.04)
    u = np.column_stack([np.ones(len(w)), np.clip((x - avg) / sd, -2.5, 2.5)])
    # Regresión del error de 334R sobre la discrepancia de relojes y su interacción con calidad.
    A = u * (x[:, 1:2] - x[:, 0:1])
    y = np.array([t - b["t"] for _, b, n, t in rows])
    initial = np.zeros(u.shape[1])
    initial[0] = 0.5
    penalty = np.eye(len(initial)) * ridge
    penalty[0, 0] = 8
    theta = initial
    for _ in range(12):
        v = w * 0.45 / np.maximum(0.45, abs(A @ theta - y))
        theta = np.linalg.solve(
            (A.T * v) @ A + penalty, (A.T * v) @ y + penalty @ initial
        )
    return {"avg": avg.tolist(), "sd": sd.tolist(), "theta": theta.tolist()}


def select(rows):
    ids = sorted({a[0] for a in rows})
    folds = {
        h: i % 5 for i, h in enumerate(np.random.default_rng(351).permutation(ids))
    }
    candidates = [100, 30, 300, "0.5", "0.0", "1.0"]
    logs = []
    for k in candidates:
        stats = []
        for j in range(5):
            cfg = fit([r for r in rows if folds[r[0]] != j], k)
            for h, b, n, y in rows:
                if folds[h] != j:
                    continue
                t = b["t"] + weight(b, n, cfg) * (n["t"] - b["t"])
                e = abs(t - y)
                same = b["side"] == (1 if y >= 8 else -1)
                stats.append(
                    (
                        e,
                        int(same and e < 0.5),
                        float(
                            min(e, 2) + 0.5 * int(e >= 1) - 0.65 * int(same and e < 0.5)
                        ),
                    )
                )
        logs.append(
            {
                "ridge": k,
                "mae": float(np.mean(stats, 0)[0]),
                "joint": int(np.sum(stats, 0)[1]),
                "loss": float(np.mean(stats, 0)[2]),
            }
        )
    choice = min(logs, key=lambda a: a["loss"])["ridge"]
    return {
        "model": fit(rows, choice),
        "selected": choice,
        "folds": logs,
        "developmentHands": len(ids),
        "developmentReadings": len(rows),
    }


def main():
    import torch

    torch.set_num_threads(1)
    history = []
    unsafe = []
    veto = []
    safe = []
    for tag in ("desarrollo", "cal"):
        rows, z = features(tag)
        measures = integrate(z, ensemble(z, False))
        for r, n in zip(rows, measures, strict=True):
            t = float(r["T"]) if r["T"] else None
            q = evidence(n)
            if tag == "desarrollo" and (old := prior(r)) is not None:
                if t and old["at"] >= float(r["start"]) + t - 1e-7 and supported(n):
                    history.append((r["seed"], old, n, t))
                if t and supported(n):
                    veto.append(q)
            if eligible(n):
                bad = (
                    t is None
                    or (n["t"] >= 8) != (t >= 8)
                    or n["start"] + 9.9 < float(r["start"]) + (t or 0)
                )
                (unsafe if bad else safe).append(q)
    cfg = select(history)
    # Solo se permite abrir si se han observado controles elegibles de desarrollo.
    cfg.update(
        veto=float(np.quantile(veto, 0.05)),
        open=max(unsafe) + 0.05 if unsafe else 1e6,
        unsafeEligible=len(unsafe),
        eligibleWithCorrectSide=len(safe),
    )
    cfg["above"] = sum(q > cfg["open"] for q in safe)
    (HERE / "Confianza351.json").write_text(
        json.dumps(cfg, indent=2, allow_nan=False) + "\n"
    )
    print(cfg["selected"], len(history), cfg["open"], cfg["above"])


if __name__ == "__main__":
    main()
