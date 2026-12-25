import json, numpy as np
from decision544 import inspect, choose
from rutas544 import WORK, HERE
from optica538 import WINDOWS
from analisis544 import objective
from metricas538 import counts


def calibrate(data, m, ok):
    risk = [[], [], []]
    for k, rows, track in zip(WINDOWS, data, ok):
        y, visible = objective(m, k)
        for good, label, target, r in zip(visible, y, track, rows):
            valid, s, t, _, b = inspect(r)
            if valid and (not good or not target or abs(label - t) >= 0.5):
                risk[b].append(s)
    maxima = [max(pool, default=0) for pool in risk]
    cuts = [round(max(0.575, s) + 0.015, 6) for s in maxima]
    card = dict(cuts=cuts, maxima=maxima, n=[len(a) for a in risk])
    for k, rows in zip(WINDOWS, data):
        card[str(k)] = counts(m, k, [choose(a, cuts)[0] for a in rows])
    return card


if __name__ == "__main__":
    with np.load(WORK / "cal.npz") as f:
        result = calibrate(f["a"], json.loads(str(f["meta"])), f["ok"])
    print(result)
    (HERE / "Desarrollo544.json").write_text(json.dumps(result, indent=2) + "\n")
