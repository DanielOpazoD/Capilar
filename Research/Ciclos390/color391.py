"""Solo contraste óptico. Muestreo antes del códec y fusión retrospectiva."""

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TIMES = 0.5 + np.arange(38) / 4
TAIL = TIMES >= 8
RATES = ("crf17", "crf28")


def step(hz):
    if hz not in (1, 2, 4):
        raise ValueError("Se admiten 1, 2 y 4 Hz")
    return int(4 / hz)


def signal(x):
    y = np.asarray(x, float)
    if y.shape != (38,) or not np.isfinite(y).all():
        raise ValueError("Se esperan 38 ventanas válidas")
    return y


def encode(x, hz):
    """Contraste de captura en formato de 16 bits con signo."""
    z = np.rint(signal(x)[:: step(hz)] * 64)
    if z.min() < -32768 or z.max() > 32767:
        raise ValueError("Fuera de escala")
    return z.astype("<i2").tobytes()


def decode(packet, hz):
    indices = np.arange(0, 38, step(hz))
    if not isinstance(packet, bytes) or len(packet) != 2 * len(indices):
        raise ValueError("Paquete incompleto")
    return indices, np.frombuffer(packet, dtype="<i2").astype(float) / 64


def interpolate(packet, hz):
    idx, v = decode(packet, hz)
    return np.interp(np.arange(38), idx, v)


def kernel(errors):
    """Segundo momento sin centrar. Regularización diagonal del 10 %."""
    e = np.asarray(errors, float)
    if e.ndim != 2 or e.shape[1] != 38 or len(e) < 2 or not np.isfinite(e).all():
        raise ValueError("Residuos históricos inválidos")
    m = e.T @ e / len(e)
    return 0.9 * m + np.diag(0.1 * np.diag(m) + 1e-6)


def fuse(corrected, packet, hz, moment):
    """Se preservan las observaciones cuantizadas en sus instantes respectivos."""
    c = signal(corrected)
    idx, v = decode(packet, hz)
    k = np.asarray(moment, float)
    if k.shape != (38, 38) or not np.isfinite(k).all():
        raise ValueError("Matriz de dependencia inválida")
    out = c + k[:, idx] @ np.linalg.solve(k[np.ix_(idx, idx)], v - c[idx])
    out[idx] = v
    return out


def causal(direct, packet, hz, raw_moment):
    """Ablación posterior. Cada estimación consume solo ventanas ya disponibles."""
    d = signal(direct)
    idx, values = decode(packet, hz)
    k = np.asarray(raw_moment, float)
    if k.shape != (38, 38) or not np.isfinite(k).all():
        raise ValueError("Matriz de dependencia inválida")
    out = d.copy()
    for j, a in enumerate(idx, start=1):
        active = idx[:j]
        stop = idx[j] if j < len(idx) else 38
        beta = np.linalg.solve(k[np.ix_(active, active)], values[:j] - d[active])
        out[a + 1 : stop] += k[a + 1 : stop, active] @ beta
        out[a] = values[j - 1]
    return out


def channels_batch(z):
    from restaurar385 import channels

    y, x = zip(*(channels(p) for p in z.reshape(-1, 39, 17, 17, 3)), strict=True)
    return np.reshape(y, (-1, 2, 38)), np.reshape(x, (-1, 2, 38, 13))


def expand(x):
    """Pendientes y segundas diferencias sobre tres escalas en espacio y dos en tiempo."""
    features = [x]
    v = x[..., :9]
    n = np.arange(38)
    for d in (1, 4):
        before = v[..., (n - d).clip(0, 37), :]
        after = v[..., (n + d).clip(0, 37), :]
        features += [0.5 * (after - before), 0.5 * (before + after) - v]
    return np.concatenate(features, axis=-1)


def train():
    from evaluar385 import SEEDS, series
    from restaurar385 import fit

    rows, frames = zip(*(series(i) for i in SEEDS), strict=True)
    data = np.stack(frames)
    y, _ = channels_batch(data[:, :, 0])
    folds = np.array([r["fold"] for r in rows])
    params = {}
    pooled = []
    for k, rate in enumerate(RATES, 1):
        v, x = channels_batch(data[:, :, k])
        pooled.append((expand(x), y - v))
        errors = np.empty_like(v)
        for fold in range(4):
            u = folds != fold
            assert u.sum() == 30
            p = fit(x[u], y[u] - v[u])
            errors[~u] = y[~u] - v[~u] - x[~u] @ p["coef"]
        params[rate] = fit(x, y - v)
        params[rate]["raw_moment"] = kernel((y - v).reshape(-1, 38)).tolist()
        params[rate]["moment"] = kernel(errors.reshape(-1, 38)).tolist()
    params["blind"] = fit(*(np.concatenate(a) for a in zip(*pooled, strict=True)))
    return {
        "seeds": list(SEEDS),
        "feeds": [h for row in rows for h in row["hashes"]["encoded"][0]],
        "params": params,
    }


def export():
    from unittest.mock import patch

    import evaluar385 as tool

    fitted = train()
    cache = HERE.parents[1] / "build/ciclos390/codec391"
    seeds = range(30404001, 30404101)
    assert not set(seeds) & set(fitted["seeds"])
    cases = []
    with patch.object(tool, "CACHE", cache):
        for seed in seeds:
            r, x = tool.series(seed)
            assert not set(r["hashes"]["encoded"][0]) & set(fitted["feeds"])
            y, _ = channels_batch(x[:, 0])
            assert r["changed"]["rgb"] > 0
            case = {
                "seed": seed,
                "T": r["target"],
                "stop": r["limit"],
                "hashes": r["hashes"],
                "rgb": y[0].tolist(),
            }
            for k, rate in enumerate(RATES, 1):
                v, inp = channels_batch(x[:, k])
                c = v + inp @ fitted["params"][rate]["coef"]
                blind = v + expand(inp) @ fitted["params"]["blind"]["coef"]
                if not r["changed"][rate]:
                    assert np.array_equal(blind[0, 0], blind[0, 1])
                    assert np.array_equal(c[0, 0], c[0, 1])
                case[rate] = {
                    "direct": v[0].tolist(),
                    "corrected": c[0].tolist(),
                    "blind": blind[0].tolist(),
                }
            cases.append(case)
    (HERE / "Perfiles391.json").write_text(
        json.dumps({"fitted": fitted, "cases": cases}, allow_nan=False) + "\n"
    )


def methods(rgb, direct, corrected, blind, moment, raw_moment):
    """Ablación pareada de entradas. Solo encode tiene acceso al RGB de captura."""
    results = {"direct": direct, "corrected": corrected, "blind": blind}
    for hz in (1, 2, 4):
        packet = encode(rgb, hz)
        results[f"aux{hz}"] = interpolate(packet, hz)
        if hz < 4:
            results[f"causal{hz}"] = causal(direct, packet, hz, raw_moment)
            results[f"fusion{hz}"] = fuse(corrected, packet, hz, moment)
    late = encode(np.r_[rgb[1:], rgb[-1]], 1)
    results["fusion1_shift"] = fuse(corrected, late, 1, moment)
    return results


def early(traces, y):
    """Diferencias prematuras entre las dos películas en comparación con el parche RGB."""
    observed = np.abs(y[:, 1] - y[:, 0]) > 1e-8
    diverged = np.abs(traces[:, 1] - traces[:, 0]) > 1 / 64
    usable = observed.any(1)
    first = observed.argmax(1)
    lag = first[:, None] - np.arange(38)
    return {
        "traceable": int(usable.sum()),
        "before": int((usable & (diverged & (lag >= 1)).any(1)).sum()),
        "second": int((usable & (diverged & (lag >= 4)).any(1)).sum()),
    }


def metrics(traces, y):
    gap = (traces[:, 1] - traces[:, 0])[:, TAIL]
    target = (y[:, 1] - y[:, 0])[:, TAIL]
    return {
        "mae": np.abs(traces - y).mean((1, 2)),
        "tail": np.abs(traces - y)[:, :, TAIL].mean((1, 2)),
        "gap": np.abs(gap - target).mean(1),
        "signed": gap.mean(1),
    }


def summary(data):
    cases = data["cases"]
    assert len(cases) == len({r["seed"] for r in cases}) == 100
    y = np.asarray([r["rgb"] for r in cases])
    rng = np.random.default_rng(391)
    high = np.array([r["T"] >= 8 for r in cases])
    assert high.sum() == 50
    idx = np.hstack([rng.choice(np.flatnonzero(g), (10000, 50)) for g in (~high, high)])

    def delta(d):
        a, b = np.quantile(d[idx].mean(1), [0.025, 0.975])
        return {"mean": d.mean(), "low": a, "high": b, "better": int(np.sum(d < 0))}

    def report(v):
        signed = v["signed"]
        return {
            **{k: float(t.mean()) for k, t in v.items()},
            "positive": int((signed > 0).sum()),
            "negative": int((signed < 0).sum()),
            "equal": int((signed == 0).sum()),
        }

    out = {"rgb": report(metrics(y, y))}
    for k, rate in enumerate(RATES, 1):
        moment = np.asarray(data["fitted"]["params"][rate]["moment"])
        raw_moment = np.asarray(data["fitted"]["params"][rate]["raw_moment"])
        preds = [
            [
                methods(
                    r["rgb"][j],
                    r[rate]["direct"][j],
                    r[rate]["corrected"][j],
                    r[rate]["blind"][j],
                    moment,
                    raw_moment,
                )
                for j in range(2)
            ]
            for r in cases
        ]
        curves = {
            name: np.array([[a[name], b[name]] for a, b in preds])
            for name in preds[0][0]
        }
        v = {k: metrics(a, y) for k, a in curves.items()}
        out[rate] = {
            "early": {name: early(a, y) for name, a in curves.items()},
            "results": {name: report(scores) for name, scores in v.items()},
            "comparison": {
                f"fusion1_minus_{ref}": {
                    z: delta(v["fusion1"][z] - v[ref][z])
                    for z in ("tail", "mae", "gap")
                }
                for ref in ("corrected", "aux1")
            },
            "samePixels": [
                r["seed"] for r in cases if len(set(r["hashes"]["decoded"][k])) == 1
            ],
        }
    return out


if __name__ == "__main__":
    import sys

    if not __debug__:
        raise RuntimeError("Habilitar aserciones de integridad")
    if "--export" in sys.argv:
        export()
    obj = summary(json.loads((HERE / "Perfiles391.json").read_text()))
    text = json.dumps(obj, indent=2, allow_nan=False)
    (HERE / "Color391.json").write_text(text + "\n")
    print(text)
