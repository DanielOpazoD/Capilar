"""Perturbar un único testigo, o testigo y tejido. Nunca ajustar con estos resultados."""

from datos114 import ROOT, read, write, CACHE
from redlocal import load
from motor108 import dataset, predict
from evidencia108 import sigmoid
from auditar108 import causal
import torch, numpy as np


def assay(k, final=False):
    torch.set_num_threads(1)
    if final:
        from datos114 import data

        rows, a, _ = data(k, True)
    else:
        rows, a = dataset(k)
    nets = load()
    t = np.array([r["T"] or -1 for r in rows if r["idx"] is not None])
    ix = t > 0
    x = a.x
    log = dict(
        prefixMax=causal(nets, x),
        positive=int(ix.sum()),
        controls=int((~ix).sum()),
        tests={},
    )
    z = np.random.default_rng(11630)
    center = z.uniform(5, 32, (len(x), 1, 1))
    ramp = np.arange(38)[None, :, None] - center
    delta = (0.5 + 0.5 * np.tanh(ramp / 2)) * z.normal(size=(len(x), 1, 3)) * 0.45
    for key in ["base", "halo", "falange", "conjunto"]:
        v = x.copy()
        if key in ("halo", "conjunto"):
            v[:, :, 178:181] += delta
        if key == "falange":
            v[:, :, 185:188] += delta
        if key == "conjunto":
            cells = v[:, :, 192:].reshape(len(x), 38, 13, 4)
            cells[:, :, :, :3] += delta[:, :, None, :]
            cells[:, :, :, :3] *= np.array([0.12, 1, 1])
            v[:, :, 178] *= 0.12
            v[:, :, 185] *= 0.12
        out = predict(nets, v)
        vote = sigmoid(out[0][:, :, -1]).reshape(len(x), 4, 3).mean(2)
        dates = np.median(out[3][:, :, -1].reshape(len(x), 4, 3), 2)
        transfer = out[13].reshape(len(x), 4, 3, 38, 3, 3).mean((0, 2, 3, 5))
        if key == "base":
            v0 = vote
            t0 = dates
        tests = []
        for i in range(4):
            tests.append(
                dict(
                    family=i,
                    brier=float(((vote[:, i] - ix) ** 2).mean()),
                    dateError=float(abs(t[ix] - dates[ix, i]).mean()),
                    dateShift=float(abs(t0[ix, i] - dates[ix, i]).mean()),
                    controlVotes=int((vote[~ix, i] > 0.5).sum()),
                    newVotes=int(((vote[~ix, i] > 0.5) & (v0[~ix, i] <= 0.5)).sum()),
                    transfer=transfer[i].tolist(),
                )
            )
        log["tests"][key] = tests
        print(key, [round(c["dateShift"], 3) for c in tests], flush=True)
    write(ROOT / f"r{k if final else 116}/Referencias.json", log)


if __name__ == "__main__":
    import sys

    if "--final" in sys.argv:
        assay("119", True)
    else:
        assay(113)
