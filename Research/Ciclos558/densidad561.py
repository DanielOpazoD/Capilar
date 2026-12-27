"""Contrastes locales en pares del mismo tejido. Los gemelos nunca forman parte de las entradas."""

import json
import sys
import time
from hashlib import sha256

import numpy as np
from canales547 import quality
from nivel552 import IX

from camara558 import GROUPS, J, store
from optica559 import labels, load
from paneles558 import BLOCKS, HERE, WORK
from referencia559 import reference

ALL = {**GROUPS, **BLOCKS}
ids = sum(ALL.values(), [])
assert len(ids) == len(set(ids))
OUT = HERE / "onda"
N = 39


def delay(x, k):
    return x[:, np.maximum(0, np.arange(x.shape[1]) - k)]


def increments(x, raw, ab, z):
    # La luz de fondo no se calcula con posiciones del tejido.
    c = raw[:, IX[J], :, :3]
    shaft = x[:, IX[J], 75:99].reshape(len(x), N, 8, 3)
    mask = ab[:, None, :, 2] * quality(c).min(-1) * raw[:, IX[J]][:, :, :, 3]
    log = 22 * np.log(c.clip(7))
    color = log[:, :, :, 2] - log[:, :, :, 1]
    shaft_log = 22 * np.log(shaft.clip(7))
    site = shaft_log[:, :, :, 2] - shaft_log[:, :, :, 1]
    # La amplitud de cada punto se fija usando solo geometría y blanqueamiento temprano.
    core = (ab[:, None, :, 0] * ab[:, None, :, 1]).clip(0, 1)
    covariate = reference(z)
    pieces = [z, covariate]
    for lag in (1, 3, 6):
        v = np.minimum(mask, delay(mask, lag))
        mass = v.sum(2).clip(0.1)

        def mean(a):
            return (v * a).sum(2) / mass

        def sd(a):
            return np.sqrt(mean((a - mean(a)[:, :, None]) ** 2))

        def focus(a, q):
            return (v * q * a).sum(2) / (v * q).sum(2).clip(0.1)

        a = color - delay(color, lag)
        b = log - delay(log, lag)
        f = site - delay(site, lag)
        center = mean(a)
        scale = sd(a)
        w = v / np.maximum(
            1.0, abs(a - center[:, :, None]) / (scale * 0.9 + 0.016)[:, :, None]
        )
        mu = (w * a).sum(2) / w.sum(2).clip(0.1)
        rate = np.median(f, axis=2)
        inc = covariate - delay(covariate, lag)
        r = inc[:, :, 2] - inc[:, :, 1]
        signed = a - r[:, :, None]
        u = b[:, :, :, 0] - b[:, :, :, 1]
        g = b[:, :, :, 2] - b[:, :, :, 0]
        stats = [
            mu,
            center,
            scale,
            mean(abs(a)),
            focus(a, core),
            focus(a, 1 - core),
            mean(signed > 0.03),
            mean(signed < -0.03),
            mean(g),
            sd(g),
            mean(u),
            sd(u),
            rate,
            np.median(abs(f - rate[:, :, None]), axis=2),
            r,
            mu - r,
            mu - rate,
            mean(a > 0),
            mean((g > 0) & (a > 0)),
        ]
        pieces.append(np.stack(stats, axis=-1))
    result = np.concatenate(pieces, 2)
    assert result.shape == (len(z), N, 120) and np.isfinite(result).all()
    result = result.clip(-9, 9).astype("f")
    result[:, :, :60] = z
    return result


def filename(s):
    return WORK / f"local/{s}.npy"


def read(s):
    return np.load(filename(s), allow_pickle=False)


def measure(s):
    if filename(s).exists():
        return
    for i in range(450):
        if (WORK / f"observado/{s}.npz").exists():
            break
        time.sleep(2)
    z, ab, m = load(s)
    with np.load(store(s), allow_pickle=False) as f:
        v = increments(f["x"], f["raw"], ab, z)
    with filename(s).with_suffix(".tmp").open("wb") as file:
        np.save(file, v)
    filename(s).with_suffix(".tmp").replace(filename(s))


def gather():
    pack = {}
    seeds = {}
    for name, group in [("entrena", "forma"), ("verifica", "epoca")]:
        seeds[name] = ALL[group]
        xs = []
        ys = []
        for s in ALL[group]:
            z, _, m = load(s)
            a = labels(s, z, m)
            # Tiempo potencial bajo continuación solo como objetivo del pronóstico en desarrollo.
            b = a[:3, 1]
            assert (b > 0).all() and not a[3:, 1].any()
            y = np.column_stack((a, np.r_[b, b, np.zeros(3)]))
            xs.append(read(s))
            ys.append(y.astype("f"))
        pack[name + "_x"] = np.concatenate(xs)
        pack[name + "_label"] = np.concatenate(ys)
    dst = WORK / "nube2/banco562.npz"
    dst.parent.mkdir(exist_ok=True)
    with dst.with_suffix(".tmp").open("wb") as f:
        np.savez_compressed(f, **pack)
    dst.with_suffix(".tmp").replace(dst)
    card = dict(
        seeds=seeds,
        shapes={k: v.shape for k, v in pack.items()},
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in pack.items()},
        input=sha256(dst.read_bytes()).hexdigest(),
    )
    (OUT / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["shapes"], card["input"], flush=True)


if __name__ == "__main__":
    (OUT / "nube").mkdir(parents=True, exist_ok=True)
    (WORK / "local").mkdir(exist_ok=True)
    for name in sys.argv[1:]:
        if name == "nube":
            gather()
            continue
        for idx, s in enumerate(ALL[name]):
            measure(s)
            if idx % 8 == 0:
                print(name, idx + 1, s, flush=True)
