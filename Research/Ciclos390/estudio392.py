"""Comprobar invariancia ante luz, discriminación y sensibilidad a contaminación."""

import json
from pathlib import Path

import numpy as np

from ajustar392 import paired
from referencia392 import _INVERSE, _PROJECTION, _RESPONSE, _chroma, extract, reference

HERE = Path(__file__).resolve().parent


def field(ref, center):
    """Experimento secundario, interpolación de cuadrantes al centro. Sin muestras diana."""
    x = (center[..., 0] - 12) / 24
    y = (center[..., 1] - 20) / 40
    x, y = np.clip(x, 0.0, 1.0), np.clip(y, 0.0, 1.0)
    near = np.stack([(1 - x) * (1 - y), x * (1 - y), (1 - x) * y, x * y], -1)
    w = np.minimum(ref[..., 3] / 12.0, 1.0) / (1 + (ref[..., 4] / 2.0) ** 2)
    w *= near
    mass = w.sum(-1, keepdims=True)
    rgb = np.sum(w[..., None] * ref[..., :3], -2) / np.maximum(mass, 1e-6)
    return _chroma(rgb) @ _RESPONSE.T, mass[..., 0] >= 0.4


def contamination(z):
    ref = z["ref"].astype(float)
    q = z["confidence"].astype(float)
    keep = reference(ref, q)[1] > 0
    n = int(keep.sum())
    out = {}
    for tag, channels in [
        ("exterior", (1, 2)),
        ("falange", (4, 5)),
        ("ambos", (1, 2, 4, 5)),
    ]:
        altered = ref.copy()
        altered[:, :, channels] -= 9.0
        _, confidence, _ = reference(altered, q)
        out[tag] = {"original": n, "blocked": int((keep & (confidence == 0)).sum())}
    return out


def summarize(versions, a, b, eligible):
    # Agrupación por par antes de combinar pares, cada ventana pesa igual dentro del par.
    mask = eligible[a] & eligible[b]
    out = {
        "pairs": len(a),
        "possible": int(mask.size),
        "windows": int(mask.sum()),
        "supported": int(mask.any(1).sum()),
    }
    for name, s in versions.items():
        d = np.abs(s[a] - s[b]).mean(axis=2)
        mae = (d * mask).sum(1) / np.maximum(1, mask.sum(1))
        out[name] = float(mae[mask.any(1)].mean())
    return out


def order(rows, z, versions, eligible):
    index = {(r["seed"], r["light"], r["slot"]): i for i, r in enumerate(rows)}
    assert len(index) == len(rows)
    a, b = np.array(
        [
            (i, index[r["seed"], r["light"], r["match"]])
            for i, r in enumerate(rows)
            if r["case"] == "detenida"
        ]
    ).T
    same = z["valid"][a] & z["valid"][b] & (abs(z["start"][a] - z["start"][b]) < 1e-5)
    ok = same & eligible[a, -3:].all(1) & eligible[b, -3:].all(1)
    out = {"possible": len(a), "eligible": int(ok.sum())}
    for name, s in versions.items():
        tail = np.median(s[:, -3:], axis=2).mean(axis=1)
        gap = tail[a[ok]] - tail[b[ok]]
        out[name] = {"ordered": int((gap > 0).sum()), "margin": float(np.median(gap))}
    return out


def run(bank, tag):
    from luz378 import _references

    rr, z = bank.read(tag), bank.profiles(tag)
    a, b = paired(rr, z)
    ref = np.zeros((len(rr), 38, 4, 5))
    center = np.zeros((len(rr), 38, 2))
    for i, r in enumerate(rr):
        if z["valid"][i]:
            with np.load(
                bank.ROOT / "fotos" / (r["key"] + ".npz"), allow_pickle=False
            ) as q:
                assert q["sha"].item() == r["sha"]
                ref[i] = q["ref"]
                center[i] = q["center"][1:]
    spatial, ok = field(ref, center)
    r = z["ref"].astype(float)
    c = z["confidence"].astype(float)
    ext = _chroma(r[..., :3])
    mix = _references(r, c)[3]
    b378 = (mix @ _PROJECTION)[..., None]
    prior = _chroma((r @ _INVERSE).clip(-20, 20)) @ _PROJECTION
    raw = 0.74 * z["g"].astype(float) + 0.26 * z["b"].astype(float) + prior[..., None]
    gain, confidence, _ = reference(r, c)
    usable = (confidence > 0) & z["valid"][:, None]
    local = raw - gain
    np.testing.assert_allclose(
        extract(z)[..., :13][usable], np.clip(local[usable] / 25.0, -2, 3), atol=5e-7
    )
    versions = {
        "raw": raw,
        "mix378": raw - b378,
        "ext": raw - (ext @ _PROJECTION)[..., None],
        "mean": raw - (ext @ _RESPONSE.mean(0))[..., None],
        "zonal392": local,
    }
    return {
        "n": len(rr),
        "hands": len({r["seed"] for r in rr}),
        "support": summarize(versions, a, b, usable),
        "order": order(rr, z, versions, usable),
        "field": summarize({**versions, "field392": raw - spatial}, a, b, usable & ok),
        "contamination": contamination(z),
    }


if __name__ == "__main__":
    import banco378
    import banco384

    output = {}
    for bank in (banco378, banco384):
        for tag in ("examen", "replica"):
            key = bank.__name__ + "_" + tag
            output[key] = run(bank, tag)
            print(key, output[key], flush=True)
    (HERE / "Estudio392.json").write_text(
        json.dumps(output, indent=2, allow_nan=False) + "\n"
    )
