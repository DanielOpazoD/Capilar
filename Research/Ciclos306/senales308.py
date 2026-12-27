"""Medir una misma toma con y sin compensación residual. No se consulta otra escena."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

from residuo307 import adjust
from train306 import Net

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos306"


@lru_cache(None)
def model(i):
    m = Net(i // 2)
    with np.load(ROOT / f"nube/pesos/color{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files})
    return m.eval()


@torch.inference_mode()
def read(x, raw):
    n = len(x)
    y, stats, _ = adjust(raw, x)
    v = torch.as_tensor(np.concatenate([x, y]), dtype=torch.float32)

    def packed(i):
        p, t, r, l, h, _loc, delta = model(i)(v)
        tension = delta[:, :, :, 0] - delta[:, :, :, 1]
        internal = tension[:, :, 2:7].mean(2) - tension[:, :, 1]
        return torch.stack(
            [
                p.sigmoid(),
                t,
                r[:, -5:].mean(1),
                r[:, -4:].amax(1),
                l,
                h,
                internal.std(1),
            ],
            1,
        )

    # vista, muestra, red, indicador
    z = (
        torch.stack([packed(i) for i in range(8)], 1)
        .numpy()
        .reshape(2, n, 8, 7)
        .astype(float)
    )
    p, t, tail, end, lo, hi, field = np.moveaxis(z, -1, 0)

    def spread(b):
        return np.mean(abs(b[0] - b[1]), axis=1)

    def collapse(b):
        return np.median(b, axis=(0, 2))

    results = dict(
        prob=p.mean((0, 2)),
        floor=np.sort(p.min(0), axis=1)[:, 1],
        fragility=spread(p),
        wobble=spread(t),
        deficit=collapse(tail),
        bound=np.quantile(end, 0.8, axis=(0, 2)),
        uncertainty=tail.std((0, 2)),
        clock=collapse(t),
        sd=t.std((0, 2)),
        upper=collapse(t + hi),
        lower=collapse(t - lo),
        correctionNet=collapse(field[:, :, 4:]),
        deltaT=abs(np.median(t[0], axis=1) - np.median(t[1], axis=1)),
        **stats,
    )
    for i in range(4):
        results[f"p{i}"] = p[0, :, 2 * i : 2 * i + 2].mean(1)
        results[f"t{i}"] = t[0, :, 2 * i : 2 * i + 2].mean(1)
        results[f"end{i}"] = tail[0, :, 2 * i : 2 * i + 2].mean(1)
    if not all(np.isfinite(a).all() for a in results.values()):
        raise ValueError("Reconstrucción no finita")
    return results


def evidence(x, raw, mask=None):
    if x.shape != (len(x), 38, 92) or raw.shape != (len(x), 39, 150, 4):
        raise ValueError("Dimensiones incorrectas")
    if not np.isfinite(x).all() or not np.isfinite(raw).all():
        raise ValueError("Registro no finito")
    torch.set_num_threads(1)
    ids = np.arange(len(x)) if mask is None else np.flatnonzero(mask)
    d = {}
    for i in range(0, len(ids), 48):
        take = ids[i : i + 48]
        for k, v in read(x[take], raw[take]).items():
            if k not in d:
                d[k] = np.zeros(len(x))
            d[k][take] = v
    return d


if __name__ == "__main__":
    from regla250 import allowed, measures
    from senales301 import development

    a, h, raw = development()
    mask = allowed(a, measures(a), 1.0) | a["admitted"]
    signals = evidence(a["profile"], raw, mask)
    np.savez(CACHE / "dev.npz", **signals, calculated=mask)
    print(len(h), int(mask.sum()), flush=True)
