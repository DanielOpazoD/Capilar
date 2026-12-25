"""Medir el tejido, la falange y dos referencias alejadas sin usar los gemelos."""

import json
import sys
import time
from hashlib import sha256

import numpy as np
from canales547 import quality
from nivel552 import IX, K, fixed

from camara558 import GROUPS, WORK, J, T, bank, store, times
from paneles558 import BLOCKS, HERE

D = 60
S = len(T)
L = 2 + S * 6


def average(a, w, dim=2):
    return (a * w[..., None]).sum(dim) / w.sum(dim).clip(0.01)[..., None]


def ambient(bg):
    """A y B se eligen por geometría. Con cualquiera ausente la confianza cae a cero."""
    b = bg.reshape(*bg.shape[:2], 2, 6)
    q = np.minimum(b[:, :, :, 3] / 12, 1) * b[:, :, :, 5]
    q *= np.exp(-np.maximum(0, b[:, :, :, 4] - 0.025) / 0.05)
    split = abs(b[:, :, 0, :3] - b[:, :, 1, :3]).max(2)
    trust = np.sqrt(q.prod(2)) * np.exp(-np.maximum(0, split - 0.012) / 0.035)
    use = (q.min(2) > 0.15) & (split < 0.065)
    return 22 * average(b[:, :, :, :3], q) * use[..., None], trust * use, split


def features(x, raw, ab, bg):
    ids = IX[J]
    assert np.allclose(x[:, ids, 140], T, atol=0.018)
    p = raw[:, ids, :, :3]
    ph = x[:, ids, 75:99].reshape(len(x), S, 8, 3)

    def rel(rgb):
        log = np.log(rgb.clip(7))
        q = quality(rgb).min(-1)
        return 22 * (log - log[:, 1:2]), np.minimum(q, q[:, 1:2]), log

    delta, q, log = rel(p)
    ext, r, _ = rel(ph)
    q *= ab[:, None, :, 2]
    amp = K @ q[:, :, :, None]
    sector = (K @ (q[:, :, :, None] * delta)) / amp.clip(0.02)
    grid = np.concatenate([sector, amp], 3)
    tissue = average(delta, q)
    shaft = average(ext, r)
    scene, trust, split = ambient(bg)
    color = average(log, q)
    shade = 22 * (color[:, :, 2] - color[:, :, 1] - 0.28)
    blue = 22 * (color[:, :, 0] - color[:, :, 1] + 0.10)
    w = ab[:, :, 2]
    contact = (w * ab[:, :, 0]).sum(1) / w.sum(1).clip(0.1)
    bleach = (w * ab[:, :, 1]).sum(1) / w.sum(1).clip(0.1)
    extra = np.broadcast_to(np.stack([contact, bleach], 1)[:, None], (len(x), S, 2))
    aux = np.stack(
        [
            trust,
            split * 22,
            r.mean(2),
            shade,
            blue,
            (color[:, :, 1] - 4.8) * 4,
            q.mean(2),
        ],
        2,
    )
    z = np.concatenate(
        [
            grid.reshape(len(x), S, 36),
            tissue,
            shaft,
            scene,
            aux,
            x[:, ids, 132:137],
            extra,
            np.ones_like(trust[..., None]),
        ],
        2,
    )
    assert z.shape == (len(x), S, D) and np.isfinite(z).all()
    return z.clip(-10, 10).astype("f")


def make(s):
    path = WORK / f"observado/{s}.npz"
    if path.exists():
        return
    for _ in range(600):
        file = WORK / f"fondo/{s}.npy"
        if file.is_file():
            break
        time.sleep(3)
    with np.load(store(s), allow_pickle=False) as f:
        x, r, d = f["x"], f["raw"], f["desc"]
        meta = json.loads(str(f["meta"]))
        meta = [
            {
                k: b[k]
                for k in (
                    "onset",
                    "center",
                    "confidence",
                    "second",
                    "quality",
                    "rad",
                    "veto",
                )
            }
            for b in meta
        ]
    anchor = fixed(x, r, d)
    bg = np.load(file)
    z = features(x, r, anchor, bg)
    with path.with_suffix(".tmp").open("wb") as f:
        np.savez(f, z=z, ab=anchor, meta=json.dumps(meta), bg=bg)
    path.with_suffix(".tmp").replace(path)


def load(s):
    with np.load(WORK / f"observado/{s}.npz", allow_pickle=False) as f:
        return f["z"], f["ab"], json.loads(str(f["meta"]))


def check(rows, s):
    assert [(r["case"], r["crf"]) for r in rows] == [
        (k, crf) for k in ("llega", "detenida", "nula") for crf in (0, 18, 28)
    ]
    assert all(r["seed"] == s for r in rows)


def labels(s, z, m):
    assert (
        s in GROUPS["entrena"] + GROUPS["verifica"] + BLOCKS["forma"] + BLOCKS["epoca"]
    )
    rows = json.loads((bank(s) / f"meta/{s}.json").read_text())
    check(rows, s)
    out = []
    for i, (r, obs) in enumerate(zip(rows, m, strict=True)):
        t = T + obs["onset"] - times(s)[0]
        u = np.asarray(r["recovery"] or [0.0] * 301)
        frac = np.interp(t, np.arange(301) / 30, u)
        crossed = t + 1e-5 >= (r["T"] or 15.0)
        # Color del gemelo nulo emparejado por códec, con alineación de la retirada observada.
        j = 6 + i % 3
        shift = obs["onset"] - m[j]["onset"]
        null = np.interp(T + shift, T, z[j, :, 36 + 2] - z[j, :, 36 + 1])
        null -= null[1]
        gap = np.linalg.norm((np.array(obs["center"]) - m[j]["center"]) * [108, 192])
        weight = (
            (abs(shift) < 0.13 and gap < 5)
            * (z[i, :, 51] > 0.04)
            * (z[j, :, 51] > 0.04)
        )
        previous = np.interp(t - 0.8, np.arange(301) / 30, u)
        out.append(
            np.r_[
                r["case"] != "nula",
                r["T"] or 0.0,
                frac,
                crossed,
                null,
                weight,
                frac - previous,
                (r["T"] or 20.0) < t - 0.4,
            ]
        )
    return np.array(out, dtype="f")


def gather():
    pack = {}
    for name in ("entrena", "verifica"):
        parts = []
        for s in GROUPS[name]:
            z, _, m = load(s)
            parts.append((z, labels(s, z, m)))
        for lab, part in zip(("x", "label"), zip(*parts)):
            pack[name + "_" + lab] = np.concatenate(part)
            assert pack[name + "_" + lab].shape[1:] == ((S, D) if lab == "x" else (L,))
    path = WORK / "nube/banco562.npz"
    with path.with_suffix(".tmp").open("wb") as f:
        np.savez_compressed(f, **pack)
    path.with_suffix(".tmp").replace(path)
    card = dict(
        seeds={k: GROUPS[k] for k in ("entrena", "verifica")},
        shapes={k: a.shape for k, a in pack.items()},
        hashes={k: sha256(a.tobytes()).hexdigest() for k, a in pack.items()},
        input=sha256(path.read_bytes()).hexdigest(),
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["shapes"], card["input"], flush=True)


if __name__ == "__main__":
    (WORK / "observado").mkdir(exist_ok=True, parents=True)
    for group in sys.argv[1:]:
        if group == "nube":
            gather()
            continue
        for i, s in enumerate({**GROUPS, **BLOCKS}[group]):
            make(s)
            if i % 8 == 0:
                print(group, i + 1, s, flush=True)
