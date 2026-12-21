"""Respuestas del conjunto a degradaciones controladas en la selección 143."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from inferir223 import infer
from train223 import quantize, amplify, reference, color

from comprobar import HERE, read, require, sha

SEED = 2169001


def perturbations(x, y):
    """Fijar escenarios idénticos para todos los modelos y para cada par."""
    generator = torch.Generator().manual_seed(SEED)
    rows = torch.arange(len(y))
    positive = torch.where(y[:, 2] >= 0)[0]
    partner = y[positive, 2].long()
    require(len(positive) == len(partner.unique()) == 480, "Pares")
    # Redondeo a 7 bits al 100 %. Mismo ensayo de 216.
    rest = 0.30 + 0.40 * torch.rand(len(y), 1, 15, 3, generator=generator)
    rest[partner] = rest[positive]
    rounded = x.clone()
    a = rounded[:, :, :14].unflatten(-1, (2, 7))
    b = rounded[:, :, 14:66].unflatten(-1, (13, 4))
    signal = torch.cat([a[..., :3], b[..., :3]], 2)
    new = quantize(signal, rest, 127.0)
    a[..., :3] = new[:, :, :2]
    b[..., :3] = new[:, :, 2:]
    # Repetir una ventana completa, en vez de incorporar una fracción de la anterior.
    t = torch.randint(1, 37, (len(y),), generator=generator)
    t[partner] = t[positive]

    def repeat(v):
        w = v.clone()
        w[rows, t] = v[rows, t - 1]
        return w

    # Inyectar fuga cromática en uno o ambos testigos. Se conserva el promedio RGB.
    r = x[:, :, :14].unflatten(-1, (2, 7))[..., :3]
    tissue = x[:, :, 14:66].unflatten(-1, (13, 4))[..., :3]
    difference = tissue - r.mean(2, keepdim=True)
    chroma = difference - difference.mean(-1, keepdim=True)

    def leak(channels):
        v = x.clone()
        ref = v[:, :, :14].unflatten(-1, (2, 7))
        ref[:, :, channels, :3] += 0.5 * chroma.mean(2, keepdim=True)
        return v

    def contrast(scale, jitter):
        v = x.clone()
        roi = v[:, :, 14:66].unflatten(-1, (13, 4))
        roi[..., :3] += (scale - 1) * chroma + jitter
        return v

    noise = torch.randn(tissue.shape, generator=generator) * 0.05
    noise[partner] = noise[positive]
    for name, z in [
        ("clean", x),
        ("levels", rounded),
        ("temporal", repeat(x)),
        ("combined", repeat(rounded)),
        ("halo", leak(slice(0, 1))),
        ("shaft", leak(slice(1, 2))),
        ("both", leak(slice(0, 2))),
        ("low", contrast(0.5, 0)),
        ("jitter", contrast(1.0, noise)),
        ("lowJitter", contrast(0.5, noise)),
    ]:
        require(z.isfinite().all(), "Entrada")
        if name != "clean":
            require((z != x).any(), "Perturbación vacía")
        yield name, z


def forecast(z):
    pmf = z[:, :38]
    probability = pmf.sum(1)
    mid = np.arange(38) * 0.25 + 0.375
    time = (pmf @ mid) / np.maximum(probability, 1e-20)
    return probability, time


def summarize(y, z, base, index, control_arm):
    events = y[:, 0] > 0
    controls = ~events
    ix = np.flatnonzero(y[:, 2] >= 0)
    partner = y[ix, 2].astype(int)
    p, t = forecast(z)
    p0, t0 = forecast(base)
    reference_p, reference_t = forecast(control_arm)
    reference_hits = events & (abs(reference_t - y[:, 1]) < 0.5)
    reference_high = controls & (reference_p > 0.90)
    d = t - y[:, 1]
    hits = events & (abs(d) < 0.5)
    old = events & (abs(t0 - y[:, 1]) < 0.5)
    high = controls & (p > 0.90)
    before = controls & (p0 > 0.90)
    diff = abs(t[events] - t0[events])
    # Un empate dentro de la tolerancia numérica no separa los pares.
    gap = p[ix] - p[partner]
    # Ordenar bien a los gemelos y separar sus probabilidades con un
    # umbral común son propiedades distintas.
    event_high = p[ix] > 0.90
    control_high = p[partner] > 0.90
    truth = events[:, None] & (y[:, 1:2] <= (0.5 + 0.25 * np.arange(38)))
    groups = []
    for a, b in [(0, 3), (3, 6), (6, 8), (8, 10)]:
        mask = events & (y[:, 1] >= a) & (y[:, 1] < b)
        groups.append(
            {
                "from": a,
                "until": b,
                "n": int(mask.sum()),
                "mae": float(abs(d[mask]).mean()),
                "bias": float(d[mask].mean()),
                "hit": int(hits[mask].sum()),
            }
        )
    return {
        "family": index,
        "rps": float(np.square(np.cumsum(z[:, :38], axis=1) - truth).mean()),
        "brier": float(np.square(p - events).mean()),
        "brierHalf": float(np.square(z[:, 39] - hits).mean()),
        "pairs": int((gap > 1e-6).sum()),
        "pairTable": {
            "onlyEvent": int((event_high & ~control_high).sum()),
            "onlyControl": int((~event_high & control_high).sum()),
            "both": int((event_high & control_high).sum()),
            "neither": int((~event_high & ~control_high).sum()),
        },
        "ties": int((abs(gap) <= 1e-6).sum()),
        "medianGap": float(np.median(gap)),
        "mae": float(abs(d[events]).mean()),
        "hits": int(hits.sum()),
        "lost": int((old & ~hits).sum()),
        "gained": int((~old & hits).sum()),
        "over90": int(high.sum()),
        "controls99": int(((p > 0.99) & controls).sum()),
        "events90": int(((p > 0.90) & events).sum()),
        "events99": int(((p > 0.99) & events).sum()),
        "vsFamily0": {
            "newHighControls": int((high & ~reference_high).sum()),
            "removedHighControls": int((~high & reference_high).sum()),
            "newHits": int((hits & ~reference_hits).sum()),
            "lostHits": int((~hits & reference_hits).sum()),
        },
        "added": int((high & ~before).sum()),
        "removed": int((~high & before).sum()),
        "displacement": float(diff.mean()),
        "displacement95": float(np.quantile(diff, 0.95)),
        "duration": groups,
    }


@torch.inference_mode()
def evaluate(bank):
    torch.set_num_threads(1)
    digest = sha(bank)
    require(digest == read(HERE / "matrices.json")["input"], "Banco")
    with np.load(bank, allow_pickle=False) as src:
        x, y = [torch.from_numpy(src["verifica_" + k]) for k in ("x", "label")]
    tests = {}
    optical = {}
    weights = [sha(HERE / "pesos" / f"{i}.npz") for i in range(8)]
    require(
        weights == [c["sha256"] for c in read(HERE / "Entrenamiento.json")], "Pesos"
    )
    for name, w in perturbations(x, y):
        tissue = w[:, :, 14:66].unflatten(-1, (13, 4))
        ref, optical_weights = reference(tissue, w[:, :, :14].unflatten(-1, (2, 7)))
        _, gain = amplify(color(tissue[..., :3] - ref[:, :, None]))
        optical[name] = {
            "meanHaloWeight": float(optical_weights[..., 0].mean()),
            "meanGain": float(gain.mean()),
        }
        z = infer(w)
        require(z.shape == (1915, 4, 156), "Salida")
        np.testing.assert_allclose(z[:, :, :39].sum(-1), 1, atol=1e-5)
        if name == "clean":
            clean = z
            np.testing.assert_allclose(infer(w[:8].flip(0))[::-1], z[:8], atol=1e-4)
        tests[name] = [
            summarize(y.numpy(), z[:, j], clean[:, j], j, z[:, 0]) for j in range(4)
        ]
    return {
        "input": digest,
        "profiles": len(x),
        "crossings": int(y[:, 0].sum()),
        "seed": SEED,
        "weights": weights,
        "inference": sha(HERE.parent / "inferir223.py"),
        "script": sha(Path(__file__)),
        "tests": tests,
        "optical": optical,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--banco", required=True, type=Path)
    print(json.dumps(evaluate(parser.parse_args().banco), indent=2, allow_nan=False))
