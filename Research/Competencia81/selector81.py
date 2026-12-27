"""Calibración retrospectiva de la evidencia y corrección temporal."""

import json
from functools import lru_cache

import numpy as np
from experto80 import fit
from modelo77 import predict as tree
from rasgos77 import describe

from banco81 import HERE, HOME
from datos81 import unpack
from tejido81 import physical


def contrasts(e):
    # Ignore zero padding and group overlapping forecasts by their maturity.
    a = e[:, 6:].mean(1)
    out = []
    for k, h in enumerate((1, 3, 6)):
        u = a[:, h:, k]
        delta = (u[:, :, 1] - u[:, :, 0]) / (0.1 + u.mean(-1))
        out.extend(
            [
                delta.mean(1),
                delta.std(1),
                delta[:, -8:].mean(1),
                np.mean(delta > 0, 1),
                u[:, :, 0].mean(1),
                u[:, -8:, 0].mean(1),
            ]
        )
    return np.column_stack(out)


def basis(z, p, e, phys):
    s = describe(p[:, 6:].mean(1))
    aug = describe(p[:, 9:].mean(1))
    raw = describe(p[:, 6:9].mean(1))
    clocks = describe(p[:, 6:].reshape(-1, 39)).reshape(len(p), 6, -1)
    margins = np.arcsinh(phys[:, :, 3])
    a = phys.copy()
    a[:, :, 3] = margins
    time = np.median(phys[:, :, 0], 1)
    dispersion = phys[:, :, 0].std(1)
    support = contrasts(e)
    vec = np.column_stack(
        [
            z,
            s,
            raw,
            aug,
            clocks.std(1),
            support,
            a.reshape(len(z), -1),
            time,
            dispersion,
            abs(s[:, 1] - time),
            abs(s[:, 1] - z[:, 0]),
            abs(raw[:, 1] - aug[:, 1]),
        ]
    )
    assert np.isfinite(vec).all()
    return vec, s, support


def votes(z, p, e, phys, model):
    x, c, support = basis(z, p, e, phys)
    linear = ((x - model["mu"]) / model["sd"]).clip(-4, 4) @ model["b"] + model[
        "inter"
    ][0]
    gate, close, reg, bias, slow = [
        tree(x, model[f"t{i}"], model[f"v{i}"]) for i in range(5)
    ]
    corrected = c[:, 1] + bias
    center = np.median(
        np.column_stack(
            [c[:, 2], corrected, reg, z[:, 0], np.where(reg >= 6, slow, reg)]
        ),
        1,
    )
    spread = np.std(np.column_stack([c[:, 1], corrected, reg, z[:, 0]]), 1)
    advantage = support[:, ::6].mean(1)
    noise = support[:, 4::6].mean(1)
    margin = np.median(np.arcsinh(phys[:, :, 3]), 1)
    return np.column_stack(
        [
            center,
            gate,
            linear,
            close,
            c[:, 0],
            c[:, 4],
            c[:, 5],
            spread,
            advantage,
            noise,
            margin,
            reg,
            corrected,
            c[:, 1],
            z[:, 0],
            z[:, 1],
            phys[:, 0, 0],
            phys[:, 0, 2],
        ]
    )


def loaded(name):
    rr, x, z, p, e = unpack(name)
    rows = [r for r in rr if r["idx"] is not None]
    assert [r["idx"] for r in rows] == list(range(len(z)))
    f = HOME / (name + "-physical.npy")
    if not f.exists():
        np.save(f, physical(x))
    return rows, z, p, e, np.load(f)


def train():
    r, z, p, e, phys = loaded("desarrollo")
    more = loaded("ampliado")
    r += more[0]
    z, p, e, phys = [np.concatenate(pair) for pair in zip((z, p, e, phys), more[1:])]
    train = np.array(
        [a["group"] in ("examen", "replica", "escuelaA", "escuelaB") for a in r]
    )
    # Camera variants of the same development hands do not enter calibration.
    cal = np.array([a["group"] in ("confirmA", "confirmB", "ajuste") for a in r])
    assert not {a["seed"] for a, b in zip(r, train) if b} & {
        a["seed"] for a, b in zip(r, cal) if b
    }
    t = np.asarray([a["T"] + a["start"] - a["onset"] if a["T"] else -1 for a in r])
    x, c, d = basis(z, p, e, phys)
    w = fit(x[train], c[train], t[train])
    np.savez_compressed(HERE / "selector.npz", **w)
    v = votes(z, p, e, phys, w)
    np.savez(HOME / "inspeccion.npz", v=v, t=t, cal=cal, train=train)
    (HOME / "etiquetas.json").write_text(json.dumps(r))
    print(len(r), train.sum(), cal.sum())


@lru_cache
def weights():
    with np.load(HERE / "selector.npz") as f:
        return dict(f)


if __name__ == "__main__":
    train()
