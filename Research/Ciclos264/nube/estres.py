"""Ensayo interno de transferencia y coste de rechazar un cruce en la selección 143."""

import argparse, json, sys
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from inferir265 import base, juntos, detalle, tardio
from comprobar import HERE, read, sha

SEED = 265053
REPEATS = 4096
TIME = np.arange(38) * 0.25 + 0.375


def fields(z):
    cross = z[:, :, :38].sum(-1)
    assert np.all((cross > 1e-20) & (cross < 1 + 2e-6))
    return np.stack([cross, z[:, :, 41], (z[:, :, :38] @ TIME) / cross], -1)


def measure(x):
    updated, judge = juntos(x)
    foundation = base(x)
    assert np.isfinite(judge).all() and np.allclose(judge.sum(-1), 1)
    raw = fields(foundation)
    final = fields(updated)
    assert np.allclose(raw, raw[:, 0:1], rtol=1e-5, atol=1e-5)
    return raw[:, 0], final, judge


def changed(a, b):
    return dict(
        shared=int((a & b).sum()),
        removed=int((a & ~b).sum()),
        added=int((~a & b).sum()),
    )


def indicators(y, z, q=None):
    # Fecha esperada condicionada al cruce, con o sin veto auxiliar.
    p, h, t = z.T
    ok = p > 0.90
    if q is not None:
        ok = ok & (q[:, 0] >= 0.50)
    truth = y[:, 0] == 1
    return ok & ~truth, ok & truth, ok & truth & (abs(t - y[:, 1]) < 0.5)


def census(y, z, original, control, q=None):
    false, events, right = indicators(y, z, q)
    out = dict(
        controls=int(false.sum()), events=int(events.sum()), correct=int(right.sum())
    )
    for kind, ref in [("base", original), ("general", control)]:
        nf, ne, nr = indicators(y, ref)
        out[kind] = dict(
            controls=changed(nf, false),
            events=changed(ne, events),
            correct=changed(nr, right),
        )
    return out


def primary(y, z):
    p, h, t = z.T
    truth = y[:, 0] > 0
    e = t[truth] - y[truth, 1]
    slow = (y[:, 1] >= 6) & (y[:, 1] < 8) & truth
    return dict(
        brier=float(((p - truth) ** 2).mean()),
        haltBrier=float(((h - y[:, 4]) ** 2).mean()),
        mae=float(abs(e).mean()),
        hits=int((abs(e) < 0.5).sum()),
        slowHits=int((abs(t[slow] - y[slow, 1]) < 0.5).sum()),
        slowMAE=float(abs(t[slow] - y[slow, 1]).mean()),
        wrong99=int(((~truth) & (p > 0.99)).sum()),
    )


def paired(z):
    n = len(z) // 2
    p = z[:n, 0]
    q = z[n:, 0]
    h = z[n:, 1]
    gap = p - q
    brier = ((1 - p) ** 2 + q**2) / 2
    return dict(
        pairs=n,
        ordered=int((gap > 1e-6).sum()),
        ties=int((abs(gap) <= 1e-6).sum()),
        gap=float(gap.mean()),
        median=float(np.median(gap)),
        eventsHigh=int((p > 0.90).sum()),
        controlsHigh=int((q > 0.90).sum()),
        explicit=int(((p > 0.90) & (h > 0.90)).sum()),
        meanHalt=float(h.mean()),
        brier=float(brier.mean()),
    ), dict(gap=gap, brier=brier, ordered=(gap > 1e-6).astype(float))


def summary(y, raw, adjusted, judge, where):
    control = adjusted[:, 0]
    reference = dict(
        primary=primary(y, raw),
        threshold=census(y, raw, raw, control),
        pairs=paired(raw[where])[0],
    )
    rows = []
    samples = []
    for j in range(4):
        z = adjusted[:, j]
        q = judge[:, j]
        metrics, d = paired(z[where])
        rank, e = paired(q[where])
        rows.append(
            dict(
                family=j,
                primary=primary(y, z),
                threshold=census(y, z, raw, control),
                veto=census(y, raw, raw, control, q),
                pairs=metrics,
                late=rank,
                lateBrier=float(((q[:, 0] - y[:, 0]) ** 2).mean()),
                meanDateChange=float(
                    abs(z[y[:, 0] > 0, 2] - raw[y[:, 0] > 0, 2]).mean()
                ),
            )
        )
        samples.append(
            {
                k: v
                for key, obj in [("blend", d), ("late", e)]
                for k, v in [(key + "_" + name, value) for name, value in obj.items()]
            }
        )
    return dict(reference=reference, rows=rows), samples


def contrasts(samples, group):
    """Mismas manos en ambos brazos. Se conserva el número de pares de cada mano sorteada."""
    unique, cluster = np.unique(group, return_inverse=True)
    n = len(unique)
    rng = np.random.default_rng(SEED)
    take = rng.integers(0, n, size=(REPEATS, n))
    size = np.bincount(cluster)[take].sum(1)

    def estimate(delta):
        per = np.bincount(cluster, weights=delta)
        lo, hi = np.quantile(per[take].sum(1) / size, [0.025, 0.975])
        return [float(delta.mean()), float(lo), float(hi)]

    output = {}
    for code, coef in {
        "hard": [-0.5, 0.5, -0.5, 0.5],
        "light": [-0.5, -0.5, 0.5, 0.5],
        "interaction": [1, -1, -1, 1],
        "both": [-1, 0, 0, 1],
    }.items():
        output[code] = {
            key: estimate(sum(a * row[key] for a, row in zip(coef, samples)))
            for key in samples[0]
        }
    return output


def perturbations(pairs):
    """Pruebas ópticas tardías distintas del generador. Los gemelos comparten cada intervención."""
    n = len(pairs) // 2
    assert np.array_equal(pairs[:n, :20], pairs[n:, :20])
    step = np.zeros(38, dtype=np.float32)
    step[25:31] = np.linspace(0, 1, 6)
    step[31:] = 1.0
    for sign, tag in [(1.0, "greenPlus"), (-1.0, "greenMinus")]:
        v = pairs.copy()
        v[:, :, 15:34:4] += sign * 0.11 * step[None, :, None]
        yield tag, v
    # Los dos testigos cambian de forma abrupta y en direcciones contrarias.
    v = pairs.copy()
    v[:, 28:, 1] += 0.16
    v[:, 28:, 8] -= 0.08
    yield "references", v
    # Destello de tres ventanas en la periferia, en intensidad relativa lineal.
    v = pairs.copy()
    patch = v[:, 29:32, 34:66].reshape(len(v), 3, 8, 4)
    patch[..., :3] = 4 * np.log(
        np.exp(patch[..., :3] / 4)
        + np.array([0.06, 0.19, 0.06], np.float32)[None, :, None, None]
    )
    assert (v != pairs).any()
    yield "rimFlash", v
    # Prueba nula. Sin contraste observable del desenlace no debe quedar discriminación.
    v = pairs.copy()
    v[:, 20:] = v[:, 19:20]
    assert np.array_equal(v[:n], v[n:])
    yield "sameEnd", v


def evaluation(bank):
    hands = read(HERE / "Pares.json")
    assert sha(bank) == hands["bank"]
    with np.load(bank, allow_pickle=False) as source:
        x = source["verifica_x"]
        y = source["verifica_label"]
    info = hands["rows"]["verifica"]
    pos = np.array(info["positive"])
    group = np.array(info["hand"])[pos]
    neg = y[pos, 2].astype(int)
    assert (group == np.array(info["hand"])[neg]).all()
    where = np.r_[pos, neg]
    assert len(pos) == 212 and (y[neg, 4] == 1).all()
    demo = x[where[:41]]
    a, b = juntos(demo)
    np.testing.assert_array_equal(a, detalle(demo))
    np.testing.assert_array_equal(b, tardio(demo))
    raw, blend, judge = measure(x)
    original, samples = summary(y, raw, blend, judge, where)
    cases = {}
    block = x[where]
    for tag, v in perturbations(block):
        assert np.array_equal(v[:, :20], block[:, :20])
        cases[tag] = summary(y[where], *measure(v), np.arange(len(v)))[0]
        if tag == "sameEnd":
            for row in cases[tag]["rows"]:
                assert row["pairs"]["ties"] == row["late"]["ties"] == len(pos)
    return dict(
        bank=hands["bank"],
        inputs=sha(HERE / "Pares.json"),
        source=sha(Path(__file__)),
        inference=sha(HERE.parent / "inferir265.py"),
        weights=[sha(HERE / f"pesos/{i}.npz") for i in range(8)],
        seed=SEED,
        bootstrap=REPEATS,
        actual=original,
        contrasts=contrasts(samples, group),
        tests=cases,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--banco", type=Path, required=True)
    torch.set_num_threads(1)
    print(json.dumps(evaluation(ap.parse_args().banco), indent=2, allow_nan=False))
