"""Localizar inversiones en 418. Sondas lineales e intercambio de ventanas entre gemelos de desarrollo."""

import json

import numpy as np
import torch
from inferir414 import net
from lector418 import verify
from metricas418 import read

from datos420 import HERE, Z


def stages(m, x):
    z = ((x - m.center) / m.scale).clamp(-5, 5)
    yield z
    h = m.features(z)
    yield h
    for block in m.stack:
        h = block(h.transpose(1, 2)).transpose(1, 2)
        yield h


def summarize(h):
    return torch.cat(
        [h[:, :8].mean(1), h[:, 18:26].mean(1), h[:, 26:32].mean(1), h[:, 32:].mean(1)],
        1,
    )


def margin(m, h):
    a = m.attention(h).softmax(1).transpose(1, 2) @ h
    c = m.context(torch.cat([a.flatten(1), h.mean(1), h[:, -4:].mean(1)], 1))
    g = torch.lerp(m.global_head(c), m.alternate(c), m.gate(c).sigmoid())[:, :3]
    return g[:, 2] - g[:, :2].logsumexp(1)


def probe(v, x, y):
    center = x.mean(0)
    scale = x.std(0).clip(0.01)
    u = ((x - center) / scale).clip(-4, 4)
    w = np.linalg.solve(
        u.T @ u + 0.04 * len(u) * np.eye(u.shape[1]), u.T @ (y - y.mean())
    )
    return ((v - center) / scale).clip(-4, 4) @ w


def intervene(m, h, depth, begin, end):
    # La entrada contiene todos los positivos seguidos de sus controles.
    a = h.clone()
    a[:, begin:end] = h.roll(len(h) // 2, dims=0)[:, begin:end]
    if depth == 0:
        a = m.features(a)
    for block in list(m.stack)[max(depth - 1, 0) :]:
        a = block(a.transpose(1, 2)).transpose(1, 2)
    a, b = margin(m, a).chunk(2)
    return (a - b).numpy()


@torch.inference_mode()
def run():
    verify()
    torch.set_num_threads(1)
    rows = read()
    source = list(map(json.loads, (Z / "dev.jsonl").open()))
    x = np.load(Z / "screen.npy")
    assert len(source) == len(x) == 3840
    for r, d in zip(rows, source[2880:], strict=True):
        assert int(r["seed"]) == d[3] and (float(r["T"] or 0) == (d[0] or 0))
    train = [i for i, d in enumerate(source[:2880]) if d[1]["valid"]]
    y = np.array([float(bool(source[i][0])) for i in train])
    ids = {r["key"]: i + 2880 for i, r in enumerate(rows)}
    pairs = json.loads((HERE.parent / "Ciclos414/Inversion418.json").read_text())[
        "pairs"
    ]
    a, b = np.array([[ids[p["key"]], ids[p["control"]]] for p in pairs]).T
    ix = np.flatnonzero([p["fp"] for p in pairs])
    assert len(ix) == 6
    fixed = torch.from_numpy(x[np.r_[a[ix], b[ix]]])
    values = []
    effects = []
    for seed in range(16):
        m = net(seed)
        items = [[] for _ in range(7)]
        for batch in torch.from_numpy(x).split(128):
            for j, h in enumerate(stages(m, batch)):
                items[j].append(summarize(h).numpy())
        pred = []
        for chunks in items:
            f = np.concatenate(chunks).astype(float)
            pred.append(probe(f[a], f[train], y) - probe(f[b], f[train], y))
        values.append(pred)
        layers = []
        for j, h in enumerate(stages(m, fixed)):
            d = [
                intervene(m, h, j, l, r)
                for l, r in [(0, 0), (0, 22), (22, 38), (0, 38)]
            ]
            np.testing.assert_allclose(d[0], -d[-1], atol=1e-5)
            layers.append(d[:3])
        effects.append(layers)
    effects = np.mean(effects, 0)
    scores = np.mean(values, 0)
    names = ["entrada", "proyeccion"] + ["bloque" + str(i) for i in range(1, 6)]
    results = {}
    for j, k in enumerate(names):
        results[k] = {
            "correct": int(sum(scores[j] > 1e-6)),
            "tie": int(sum(abs(scores[j]) <= 1e-6)),
            "n": len(pairs),
        }
    alarms = []
    for p, i in enumerate(ix):
        alarms.append(
            {
                "key": pairs[i]["control"],
                "new": pairs[i]["newFP"],
                "probe": dict(zip(names, scores[:, i].tolist(), strict=True)),
                "intervention": dict(
                    zip(names, effects[:, :, p].tolist(), strict=True)
                ),
            }
        )
    out = {"readout": results, "alarms": alarms, "fit": len(y)}
    (HERE / "Capas421.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(results)
    print(next(r for r in alarms if r["new"]))


if __name__ == "__main__":
    run()
