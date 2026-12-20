"""Diagnóstico en 93–95. No lee los exámenes nuevos."""

from motor96 import CACHE, development, inference, fixed, loadnets
from rescate96 import indicators, initial
from importlib import import_module
import numpy as np, sys, torch


def get(k):
    rows, a = development()
    source = CACHE / str(k) / "cal.npz"
    if not source.is_file():
        m = import_module(f"r{k}.regla")
        out = inference(m, loadnets(k), a)
        np.savez(source, *out)
    with np.load(source) as z:
        out = list(z.values())
    return a, out, np.array([r["T"] or -1 for r in rows])


if __name__ == "__main__":
    k = int(sys.argv[1])
    torch.set_num_threads(1)
    a, out, t = get(k)
    u = indicators(a, out)
    old, _ = initial(a.anchor, a)
    ok = old < 0
    print(len(t), sum(ok), sum((t > 0) & ok))
    m = import_module(f"r{k}.regla")
    scores, dates, take = m.evidence(a, out)
    for name, eligible in [
        ("all", take),
        ("short", take & (dates[:, 0] < 4)),
        ("others", take & (dates[:, 0] >= 4)),
    ]:
        print(name, sum(eligible), sum(eligible & ok), sum(eligible & (t < 0)))
        for s in scores.T:
            limit = max(s[(t < 0) & eligible], default=0)
            sel = eligible & ok & (s > limit + 0.2)
            if not sel.any():
                continue
            e = np.abs(dates[sel] - t[sel, None])
            print(
                round(float(limit), 2),
                sum(sel),
                np.round(e.mean(0), 3),
                (e < 0.5).sum(0),
            )
