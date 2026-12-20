"""Datos sintéticos. Separar lo que conoce el observador de lo que conoce el simulador."""

from pathlib import Path
import json, hashlib
import numpy as np
from rasgos83 import curves, END

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos84"
OLD = CACHE.parent / "r83"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text())


def write(p, a):
    p.write_text(json.dumps(a, ensure_ascii=False, allow_nan=False, indent=1) + "\n")


def scene(x, out, v):
    """N × 38 ventanas × F canales. Nunca recibe brazos, claves, máscaras de verdad ni manos."""
    a, b, t, stop, d, u = curves(out)
    rgb = x[..., :3].astype("f")
    delta = rgb[:, 1:] - rgb[:, :1]
    halo = delta[:, :, 13]
    shaft = delta[:, :, 14]
    ref = halo * 0.3 + shaft * 0.7
    diff = delta[:, :, :13] - ref[:, :, None]
    log = np.log((rgb[:, 1:] + 8) / (rgb[:, :1] + 8))
    chrom = log[:, :, :13] - 0.3 * log[:, :, 13:14] - 0.7 * log[:, :, 14:]
    init = diff[:, :3].mean(1, keepdims=True)
    fraction = (diff * init).sum((2, 3)) / (16 + (init**2).sum((2, 3)))
    first = chrom[:, :3].mean(1, keepdims=True)
    vascular = first[..., 1] - first[..., 0]
    trend = chrom[..., 1] - chrom[..., 0]
    ratio = (trend * vascular).sum(2) / (0.0004 + (vascular**2).sum(2))
    fields = [
        a.mean(1),
        a.std(1),
        b.mean(1),
        b.std(1),
        stop.mean(1),
        stop.std(1),
        d.mean(1),
        d.std(1),
        u.mean(1),
        (END - t).mean(1),
        fraction,
        ratio,
        x[:, 1:, :13, 3].mean(2, dtype="f"),
        np.broadcast_to(END / 10, a.shape[::2]),
    ]
    for g in (0, 3, 6, 9):
        for y in (a, b):
            fields.append(y[:, g : g + 3].mean(1))
    for layer in (
        diff.mean(2) / 10,
        diff.std(2) / 5,
        chrom.mean(2) * 12,
        (halo - shaft) / 8,
        ref / 12,
    ):
        fields.extend(layer.transpose(2, 0, 1))
    values = np.stack(fields, -1).astype("f")
    assert np.isfinite(values).all()
    return values.clip(-8, 8)


def extract(rr, x, v, out):
    feats = scene(x, out, v)
    return feats


def previous():
    from politica83 import policy, signals, weights, decide

    rr = read(OLD / "dev.json")
    with np.load(OLD / "dev.npz") as f:
        x, v = f["x"], f["v"]
    out = np.load(OLD / "salida.npy")
    q = signals(x, v, out, weights())
    for i, r in enumerate(rr):
        assert r["idx"] == i
        r["anchor"] = decide(r["base"], r["onset"], [a[i] for a in q], policy())[0]
    return rr, x, v, out


def targets(rr):
    y = []
    for r in rr:
        if r["idx"] is None:
            continue
        assert r["idx"] == len(y)
        event = r["anchor"]
        y.append(
            [
                float(r["T"] is not None),
                r["T"] + r["start"] - r["onset"] if r["T"] else -1.0,
                event["t90"] if event else -1.0,
                event["onset"] - r["onset"] if event else 0.0,
            ]
        )
    return np.array(y, "f")


def stash(where, rr, x, v, out):
    f = extract(rr, x, v, out)
    write(where / "registros.json", rr)
    np.savez(where / "perfiles.npz", x=f, v=v, rgb=x)
    print(where.name, len(rr), f.shape, flush=True)


def baseline(k):
    import torch
    from sellar83 import verify
    from datos83 import clips
    from inferir83 import load
    from lector83 import measure

    verify()
    torch.set_num_threads(3)
    if k == "dev":
        where = CACHE / "dev"
        where.mkdir(exist_ok=True)
        stash(where, *previous())
        return
    where = CACHE / str(k)
    assert (where / "ready.json").is_file()
    groups = read(CACHE / "sets.json")[str(k)]
    rows, x, v = clips(groups, where)
    nets = load()
    out, _ = measure(rows, x, v, nets, True)
    for r in rows:
        r["origin"] = r.pop("base")
        r["anchor"] = r.pop("event")
        r["reason83"] = r.pop("reason")
        del r["online"]
    stash(where, rows, x, v, out)


if __name__ == "__main__":
    import sys

    baseline(sys.argv[1])
