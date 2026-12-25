"""Comparar un radio y dos radios al mismo coste de ocho zonas. Solo simulación."""

import csv
import json
import numpy as np
from anillo568 import A, B, measure, plane, outer
from bancoAnillo568 import trials, t, gap, release, sec, after, score
from lotes564 import HERE

# Las cuatro diagonales se muestrearían a un radio mayor, las demás se conservan.
second = outer.copy()
second[1::2] = np.sign(second[1::2]) * 172
D = plane(second)


def quadratic(p):
    u, v = p[:, 1], p[:, 2]
    return np.c_[p, u * u, u * v, v * v]


M = quadratic(D)
assert np.linalg.matrix_rank(M) == 6


def dual(z, r):
    # La nueva señal exterior conserva el residuo del plano cuadrático,
    # que podría indicar una referencia inadecuada.
    coeff = r @ np.linalg.pinv(M).T
    loss = r - coeff @ M.T
    x = z - coeff @ quadratic(A).T
    # Transferir solamente el residuo al veto del lector inicial.
    # Un residuo ortogonal en el nuevo diseño no lo es en el antiguo.
    # Generar un vector equivalente de media cuadrática igual y ortogonal a B.
    dummy = np.sqrt(np.mean(loss**2, axis=1, keepdims=True)) * np.array(
        [1, -1, 1, -1, 1, -1, 1, -1]
    )
    return measure(t, gap, x, dummy, release)


def generate(seed):
    rng = np.random.default_rng([568253, seed])
    p = np.vstack((A, B, D))
    coeff = rng.uniform(0.01, 0.061, size=(1, 6))
    waves = coeff * np.cos(
        rng.uniform(0.7, 3.0, (1, 6)) * sec + rng.uniform(0, np.pi * 2, (1, 6))
    )
    # Perturbación no cuadrática de radio comparable al del pulpejo.
    dist = (p[:, 1] - 0.28) ** 2 + (p[:, 2] + 0.18) ** 2
    spot = (
        np.exp(-dist / rng.uniform(0.21, 0.7))
        * np.sin(1.33 * sec)
        * rng.uniform(0.02, 0.08)
    )
    noise = rng.normal(0, rng.uniform(0.0008, 0.0045), (len(t), len(p)))
    noise[:, 21::2] = noise[:, 13:21:2]
    depth = rng.uniform(0.48, 1.55) * (1 + p[:, 1:] @ rng.uniform(-0.27, 0.27, (2,)))
    shape = rng.uniform(0.85, 1.6)
    spread = A[:, 1:] @ rng.uniform(-0.31, 0.31, 2)
    for mode in ("plano", "curvatura", "foco", "imitacion"):
        start = noise.copy()
        if mode == "plano":
            start[after] += waves[:, :3] @ p.T
        else:
            start[after] += waves @ quadratic(p).T
        if mode == "foco":
            start[after] += spot
        for case, d in trials:
            x = start.copy()
            if d is not None:
                y = 1 - 10 ** (-((sec / d) ** shape))
                if case == "detenida":
                    y = np.minimum(0.895, y)
                x[after, :13] -= depth[:13] * (1 - y) * (1 - y * spread)
                if case == "luz" and mode != "imitacion":
                    x[after, 13:] -= depth[13:] * (1 - y)
            x = np.round(x, 6)
            assert np.array_equal(x[:, 13:21:2], x[:, 21::2])
            if case == "llega" and d == 6.8:
                pair = x
            if case == "luz":
                assert np.array_equal(pair, x) == (mode == "imitacion")
            yield mode, case, d, x


def verify():
    rows = []
    for s in range(128):
        for mode, c, d, x in generate(s):
            one = measure(t, gap, x[:, :13], x[:, 13:21], release)
            two = dual(x[:, :13], x[:, 21:])
            rows.append(
                dict(
                    seed=s,
                    campo=mode,
                    caso=c,
                    ley=d,
                    uno=one["cruceOptico"],
                    dos=two["cruceOptico"],
                )
            )
    stats = {}
    for k in ("plano", "curvatura", "foco", "imitacion"):
        sel = [q for q in rows if q["campo"] == k]
        stats[k] = {m: score(sel, m) for m in ("uno", "dos")}
        stats[k]["nuevosFP"] = sum(
            q["caso"] in ("luz", "nula", "detenida")
            and q["uno"] is None
            and q["dos"] is not None
            for q in sel
        )
    (HERE / "Radios568.json").write_text(
        json.dumps(stats, indent=2, allow_nan=False) + "\n"
    )
    with (HERE / "Radios568.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(stats)


if __name__ == "__main__":
    verify()
