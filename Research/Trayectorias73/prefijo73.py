"""Auditoría independiente del primer cruce causal. Nunca emite una cifra de servicio."""

import sys

import numpy as np
import torch
from capas66 import save

from banco73 import HERE, ROOT, TEST
from inferir73 import load, predict
from ordenar73 import raw

GRID = np.arange(38) * 0.25 + 0.5


def first(x):
    # Primer cruce con dos ventanas por encima del 90%. La segunda solo confirma.
    pos = np.flatnonzero(
        (x[:-2] > 0.1) & (x[1:-1] <= 0.1) & (x[2:] <= 0.1) & (GRID[1:-1] >= 5.0)
    )
    if not len(pos):
        return None
    k = pos[0]
    return float(GRID[k] + 0.25 * (x[k] - 0.1) / (x[k] - x[k + 1]))


@torch.inference_mode()
def traces(nets, x):
    a = torch.from_numpy(np.ascontiguousarray(x)).float()
    t = torch.stack([m(a)[1][..., 0] * 0.28 for m in nets]).numpy()
    return np.median(t, axis=0)


def stats(rows):
    crossed = [v for v in rows if v[0] is not None]
    ok = [abs(z - t) for t, z in crossed if z is not None]
    return dict(
        crossings=len(crossed),
        controls=len(rows) - len(crossed),
        fp=sum(t is None and z is not None for t, z in rows),
        valid=len(ok),
        hit=sum(e < 0.5 for e in ok),
        mae=float(np.mean(ok)) if ok else None,
    )


def matched(nets):
    # Los 32 sextetos de verificación se reservaron para elegir pasos y no son examen.
    with np.load(ROOT / "banco73.npz", allow_pickle=False) as f:
        x = f["verifica_x"][-192:]
        labels = f["verifica_label"][-192:]
    members = [
        (i + j, i + 4 + j // 2)
        for i in range(0, len(x), 6)
        for j in (0, 2)
        if labels[i + j, 0] and labels[i + 4 + j // 2, 0]
    ]
    direct = np.concatenate(
        [
            predict(nets, x[k : k + 32], stress=False)[:, 0, :, 1]
            for k in range(0, len(x), 32)
        ]
    )
    c = np.median(direct, 1)
    seq = [m for m in nets if m.family == 0]
    curves = np.vstack([traces(seq, x[k : k + 32]) for k in range(0, len(x), 32)])
    fixed = [first(a) for a in curves]
    diffs = [abs(float(c[i] - c[j])) for i, j in members]
    prefix = [
        abs(fixed[i] - fixed[j])
        for i, j in members
        if fixed[i] is not None and fixed[j] is not None
    ]

    def desc(v):
        return dict(
            n=len(v),
            median=float(np.median(v)) if v else None,
            p90=float(np.quantile(v, 0.9)) if v else None,
            overHalf=sum(x >= 0.5 for x in v),
        )

    return dict(
        pairs=len(members),
        direct=desc(diffs),
        first=desc(prefix),
        oneOnly=sum((fixed[i] is None) != (fixed[j] is None) for i, j in members),
    )


def report(folder, nets):
    grus = [m for m in nets if m.family == 0]
    rawResults = []
    for name in TEST:
        records, obs, data = raw(folder, name)
        times = [
            first(y)
            for i in range(0, len(data), 48)
            for y in traces(grus, data[i : i + 48])
        ]
        for r, o, t in zip(records, obs, times, strict=True):
            rawResults.append((r["T"], t if o["nuevo"] == "ok" else None))
    return stats(rawResults)


if __name__ == "__main__":
    torch.set_num_threads(3)
    nets = load()
    for group in sys.argv[1:]:
        if group == "verifica":
            result = matched(nets)
        else:
            if group != "control":
                from politica73 import check

                check()
            result = report(ROOT / ("control" if group == "control" else ""), nets)
        print(group, result, flush=True)
        save(HERE / ("Prefijo-" + group + ".json"), result)
