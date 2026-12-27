"""Diagnóstico de límites con superficies conocidas sin acceder a déficit o progreso reales."""

import json
import sys

import numpy as np
from evaluar61 import score

from banco66 import seeds
from capas66 import ROOT, samples, save
from veto66 import optical


def target_maps(y):
    n = len(y)
    return y.reshape(n, 40, 2, 24, 2, 7).mean((2, 4), dtype=np.float32).transpose(0, 3, 1, 2) / 255.0


def signals(name):
    ref = json.loads((ROOT / (name + ".json")).read_text())
    b = json.loads((ROOT / (name + "-base.json")).read_text())
    cases = []
    for j, s in enumerate(seeds(name)):
        if not any(q["event"] for q in b[6 * j : 6 * j + 6]):
            continue
        with np.load(ROOT / name / f"{s}.npz", allow_pickle=False) as zz:
            stack = zz["y"]
        for k in range(6):
            r = ref[6 * j + k]
            entry = b[6 * j + k]
            e = entry["event"]
            if not e:
                continue
            assert r["key"] == entry["key"]
            ts = samples(r["fps"], round((r["start"] + 10) * r["fps"]) + 1) / r["fps"]
            cut = np.searchsorted(ts, e["at"] + 1.0e-7, side="right")
            x = target_maps(stack[k, :cut])[:, :5]
            cases.append((score(r, e), optical(x, ts[:cut], e)))
    return cases


def oracle(names):
    events = sum([signals(n) for n in names], [])

    def risk(key):
        scores = np.array([r[key] for _, r in events])
        h = np.array([v["hit"] for v, _ in events])
        f = np.array([v["fp"] for v, _ in events])
        threshold = scores[h].max()
        return dict(above=float(threshold), removed=int((f & (scores > threshold)).sum()))

    out = dict(
        names=names,
        hits=sum(v["hit"] for v, r in events),
        fp=sum(v["fp"] for v, r in events),
        rules={key: risk(key) for key in events[0][1]},
    )
    print(out, flush=True)
    save(ROOT / ("oraculo-" + names[-1] + ".json"), out)


if __name__ == "__main__":
    oracle(sys.argv[1:])
