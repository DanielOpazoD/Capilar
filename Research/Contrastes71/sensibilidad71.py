"""Intervención sobre señales. Se mantienen la falange y el anillo de referencia estabilizados."""

import numpy as np
import torch
from capas66 import save
from evaluar61 import score, stats

from banco71 import HERE, SETS, TEST
from bandas71 import summarize
from inferir71 import load, predict
from lotes71 import load_observations, read, table
from politica71 import checked, decide


def without_core(x):
    raw = x.astype("f")
    before = raw[..., 12:15]
    after = raw[..., :3]
    prior = raw[..., 9:12]
    delta = 240 * np.log(np.maximum(1, prior + before + 14) / np.maximum(1, after + before + 14))
    raw[..., 18:20] += delta[..., 1:] - delta[..., :1]
    raw[..., :3] = prior
    raw[..., 15] = 0.0
    return raw.astype("e")


def all_inputs(name, nets):
    ids = SETS[name]
    for idx in range(0, len(ids), 8):
        x, _ = load_observations(name, ids[idx : idx + 8])
        yield from predict(nets, without_core(x))


def compare():
    torch.set_num_threads(2)
    rule = checked()
    models = load()
    entries = {}
    for mode in ("original", "sinCorreccionCentral"):
        numbers = []
        error = []
        order = []
        for name in TEST:
            estimations = (
                all_inputs(name, models) if mode != "original" else [None] * (6 * len(SETS[name]))
            )
            for j, ((r, prior, p, y), new) in enumerate(
                zip(table(name, with_truth=True), estimations, strict=True)
            ):
                q = (new or p["trial"]) if y else None
                e, _ = decide(p["reference"], p["signal"], q, rule)
                numbers.append((r, score(r, prior or e)))
                if j % 6 in (0, 2):
                    prev = np.mean(q["z"]) if q else None
                if q:
                    if j % 6 in (1, 3) and prev is not None:
                        order.append(float(prev > np.mean(q["z"])))
                    s = summarize(q)
                    error.append([abs(s["g"][0] - y["g"]), abs(s["d"][0] - y["d"])])
        entries[mode] = dict(
            report=stats(numbers),
            pairedOrder=float(np.mean(order)),
            greenMAE=float(np.mean(error, 0)[0]),
            deficitMAE=float(np.mean(error, 0)[1]),
        )
    result = read(HERE / "Resultados.json")["report"]["total"]["new"]
    assert entries["original"]["report"] == result
    save(HERE / "Sensibilidad.json", entries)
    print(entries)


if __name__ == "__main__":
    compare()
