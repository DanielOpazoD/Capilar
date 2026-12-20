"""Efecto emparejado de codificación, registro y restauración. Sin reentrenar."""

import torch, numpy as np
from bancos156 import CACHE, ROOT, read, write, policy148, policy154
from confirmar153 import decide as earlier, uncertain
from confirmar159 import inputs, decide
from lector148 import screen
from lector142 import optical
from inferir152 import infer as infer152
from inferir157 import infer
from pesos157 import load
from verificar161 import methods, stats, score

target = ROOT / "r156"


def paired(delta):
    v = np.asarray(delta).reshape(-1, 2).sum(1)
    assert len(v) == 96
    rng = np.random.default_rng(158632)
    draws = v[rng.integers(len(v), size=(10000, len(v)))].mean(1)
    return dict(
        delta=int(v.sum()), interval=(100 * np.quantile(draws, [0.025, 0.975])).tolist()
    )


def align():
    meta = read(target / "Codec.json")
    keys = [k for m in meta for k in m["keys"]]
    assert len(keys) == len(set(keys)) == 192

    def order(p):
        by = {r["key"]: r for r in read(p)}
        return [by[k] for k in keys]

    compressed = order(ROOT / "r161/LecturasEstres.json")
    direct = order(target / "Lecturasrgb0.json")
    for i, (r, s) in enumerate(zip(compressed, direct, strict=True)):
        assert all(r[k] == s[k] for k in ("slot", "key", "seed", "start", "T"))
        assert (i % 2 == 0) == (s["T"] is not None)
    return keys, compressed, direct


def observations(keys, label, field):
    arr = []
    for k in keys:
        p = (
            CACHE / "registro" / f"{k}_{label}.npz"
            if label != "fixed"
            else CACHE / "codec/fijo" / f"{k}.npz"
        )
        with np.load(p) as f:
            arr.append(f[field])
    return np.stack(arr)


def xof(raw):
    x = optical(raw)
    x[:, :, :172] = 0
    return x


def components(raw):
    a = raw[:, :, :127, :3].astype(float)
    rg = (a[:, :, :, 0] - a[:, :, :, 1]).mean(2)
    return rg[:, 1:] - rg[:, :1]


def discrepancy(a, b):
    d = np.abs(a.astype(float) - b.astype(float)).reshape(len(a), -1).mean(1)
    return dict(
        mean=float(d.mean()),
        median=float(np.median(d)),
        p95=float(np.quantile(d, 0.95)),
    )


def motion(a, b):
    return [
        discrepancy(
            np.linalg.norm(a[:, :, i, :127] - b[:, :, i, :127], axis=-1),
            np.zeros_like(a[:, :, i, :127, 0]),
        )
        for i in range(2)
    ]


@torch.inference_mode()
def restore(x):
    data = torch.as_tensor(x[:, :, 178:], dtype=torch.float32)
    return (
        torch.stack([m.recover(data) for m in load() if m.family % 2]).mean(0).numpy()
    )


def color(x):
    return x[:, :, 192:].reshape(len(x), 38, 13, 4)[:, :, :, :3]


def recalc(x, prior):
    base, m, f, _ = screen(x, policy148())
    n = infer152(x, False, False)
    q = infer(x, False, False)
    risk, conflict = uncertain(x, f["persistent"])
    a, margin = earlier(n, m, f, risk, prior, policy154()["gate"], conflict)
    design = inputs(n, q, f, m, risk, prior)
    return decide(a, margin, design, read(ROOT / "r159/Politica.json")["gate"])[0]


def run():
    torch.set_num_threads(1)
    keys, c, r = align()
    masks = np.array(
        [a["idx"] is not None and b["idx"] is not None for a, b in zip(c, r)]
    )
    selected = np.flatnonzero(masks)
    common = [keys[i] for i in selected]

    def actual(rows):
        return np.array([bool(rows[i]["event"]) for i in selected])

    # El 136 puede haber emitido, antes de conocer la trayectoria posterior.
    # Reutilizar la decisión binaria interna exacta, sin inferirla de la fecha.
    with np.load(CACHE / "codec/cache/rgb0/detector.npz") as data:
        prev = data["previous"][[r[i]["idx"] for i in selected]]
    with np.load(CACHE / "cache/estres161/detector.npz") as data:
        prevC = data["previous"][[c[i]["idx"] for i in selected]]
    truth = np.array([r[i]["T"] is not None for i in selected])
    raw = observations(common, "rgb0", "x")
    fixed = observations(common, "fixed", "crf27")
    np.testing.assert_array_equal(raw, observations(common, "fixed", "rgb0"))
    own = observations(common, "crf27", "x")
    stable = observations(common, "crf27", "stable")
    clean = observations(common, "rgb0", "stable")
    coords = [observations(common, l, "coords") for l in ("rgb0", "crf27")]
    x = xof(raw)
    ref = color(x)
    orig = actual(r)
    output = dict(
        common=len(common),
        commonPositive=int(truth.sum()),
        geometry=motion(*coords),
        all={},
        stages={},
        benefits={},
        restoration={},
    )
    for label, rows in [("crf27", c), ("rgb0", r)]:
        output["all"][label] = dict(
            metrics={k: stats(rows, k) for k in methods},
            lostPositive=sum(t["idx"] is None and t["T"] is not None for t in rows),
            lostControl=sum(t["idx"] is None and t["T"] is None for t in rows),
        )
    for name in ("valid", "hit", "fp"):
        output["benefits"][name] = paired(
            [
                int(score(b, b["event"])[name]) - int(score(a, a["event"])[name])
                for a, b in zip(c, r)
            ]
        )
    signals = {}
    for name, batch in [
        ("direct", raw),
        ("fixed", fixed),
        ("free", own),
        ("atlas", stable),
        ("directAtlas", clean),
    ]:
        u = xof(batch)
        if name == "direct":
            a = orig
        elif name == "free":
            a = actual(c)
        else:
            a = recalc(u, prev if name in ("fixed", "directAtlas") else prevC)
        rgb = components(batch)
        signals[name] = rgb
        targetColor = color(xof(clean)) if name == "atlas" else ref
        before = color(u)
        restored = restore(u)
        diff = abs(before - targetColor).mean((1, 2, 3))
        after = abs(restored - targetColor).mean((1, 2, 3))
        output["restoration"][name] = dict(
            before=float(diff.mean()),
            after=float(after.mean()),
            improved=int((after < diff).sum()),
            worse=int((after > diff).sum()),
            controlsBefore=float(diff[~truth].mean()),
            controlsAfter=float(after[~truth].mean()),
        )
        output["stages"][name] = dict(
            valid=int((a & truth).sum()),
            fp=np.array(common)[a & ~truth].tolist(),
            gained=int((a & truth & ~orig).sum()),
            lost=int((orig & truth & ~a).sum()),
            contrast=discrepancy(rgb, components(clean if name == "atlas" else raw)),
        )
        print(name, output["stages"][name], flush=True)
    write(ROOT / "r158/Resumen.json", output)
    write(
        ROOT / "r158/Trazas.json",
        {
            k: {l: arr[i].round(5).tolist() for l, arr in signals.items()}
            for i, k in enumerate(common)
        },
    )


if __name__ == "__main__":
    run()
