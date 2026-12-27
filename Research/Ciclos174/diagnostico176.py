"""Diagnóstico de desarrollo en 'verifica' del banco 170. No modifica el lector."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

from fisica176 import AXIS, MODEL, filter_batch, infer, optical_deficit, particles


def without_bias(mean, scale):
    # Mismas partículas y pesos, sin deriva ni varianza de proceso.
    curves, prior, nactive = particles()
    w = np.broadcast_to(prior, (len(mean), len(prior))).copy()
    for k, curve in enumerate(curves):
        total = 0.011**2 + (1.12 * scale[:, k : k + 1]) ** 2
        error = mean[:, k : k + 1] - curve
        w -= 1.25 * np.log1p(error**2 / (4 * total))
        w -= w.max(axis=1, keepdims=True)
    w = np.exp(w)
    w /= w.sum(axis=1, keepdims=True)
    return np.column_stack(
        [w[:, :nactive].reshape(len(w), 38, -1).sum(2), w[:, nactive:].sum(1)]
    )


def score(p, y):
    p = p.astype(float)
    valid = y[:, 0].astype(bool)
    gt = valid[:, None] & (AXIS >= y[:, 1:2])
    cumul = np.cumsum(p[:, :-1], axis=1)
    return {
        "brierHorizon": float(np.mean((valid - (1 - p[:, -1])) ** 2)),
        "rankedProbabilityScore": float(np.mean((gt - cumul) ** 2)),
        "pIfCrossed": float(np.mean(1 - p[valid, -1])),
        "pIfAbsent": float(np.mean(1 - p[~valid, -1])),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("banco", type=Path)
    args = parser.parse_args()
    with np.load(args.banco, allow_pickle=False) as data:
        x, y = data["verifica_x"], data["verifica_label"]
    assert len(x) == 480
    mean, scale = optical_deficit(x)
    out, trace = filter_batch(mean, scale, True)
    np.testing.assert_allclose(out, infer(x), rtol=0, atol=1e-6)
    _, prior, n = particles()
    w = np.exp(prior)
    p0 = np.r_[w[:n].reshape(38, -1).sum(1), w[n:].sum()]
    p0 = np.broadcast_to(p0, (len(y), 39))
    scores = {
        "prior": score(p0, y),
        "withoutBias": score(without_bias(mean, scale), y),
        "permuted": score(np.random.default_rng(176).permutation(out[:, -1]), y),
        "prefix": {str(AXIS[k]): score(out[:, k], y) for k in [0, 6, 14, 22, 30, 37]},
    }
    gt = y[:, 6:44]
    near = np.abs(gt - 0.1) < 0.03
    error = lambda a: {
        "mae": float(np.abs(a - gt).mean()),
        "near": float(np.abs(a - gt)[near].mean()),
    }
    report = {
        "n": len(y),
        "nWithT90": int(y[:, 0].sum()),
        "nearSamples": int(near.sum()),
        "particles": len(w),
        "verification": scores,
        "rawDeficit": error(mean),
        "filteredDeficit": error(trace[:, :, 0]),
        "effectiveParticlesQuantiles": np.quantile(
            trace[:, -1, 2], [0.1, 0.5, 0.9]
        ).tolist(),
        "trainingBankSha256": sha256(args.banco.read_bytes()).hexdigest(),
        "opticsSha256": sha256(MODEL.read_bytes()).hexdigest(),
    }
    print(json.dumps(report, indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
