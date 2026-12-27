"""Observaciones del video. No se reciben etiquetas ni tiempo verdadero."""

from pathlib import Path
import numpy as np
from atlas80 import GRID
from datos import read, write, sha, CACHE as OLD

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos90"


def spatial(raw):
    # linear light under the sRGB assumption, black floor for near-zero channels
    srgb = raw[..., :3].astype("f") / 255.0
    lin = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    od = np.log(lin + 0.012)
    delta = od[:, 1:] - od[:, :1]
    halo = delta[:, :, 127:135].mean(2)
    shaft = delta[:, :, 135:].mean(2)
    u = delta[:, :, :127] - (0.45 * halo + 0.55 * shaft)[:, :, None]
    chrom = u[..., 1] - u[..., 0]
    blue = u[..., 2] - u[..., 0]
    # White additive reflection approximately cancels in linear R-G.
    offset = lin[:, 1:] - lin[:, :1]
    rg = offset[..., 0] - offset[..., 1]
    rg = rg[:, :, :127] - rg[:, :, 127:].mean(2, keepdims=True)
    q = raw[:, 1:, :127, 3].astype("f")
    lum = u.mean(3)
    zone = np.stack([chrom * 6, blue * 5, rg * 16, lum * 4, q], -1)[:, :, :13].reshape(
        len(u), 38, 65
    )
    x, y = GRID.T
    basis = np.stack(
        [x, y, x * y, x * x - y * y, x * x + y * y - (x * x + y * y).mean()], 1
    )
    proj = basis / (basis**2).sum(0)
    parts = [zone, halo * 4, shaft * 4, u.std(2) * 8]
    for d in (chrom * 6, lum * 4, q):
        parts.extend([d @ proj, d.mean(2, keepdims=True), d.std(2, keepdims=True)])
    parts.append(rg.mean(2, keepdims=True) * 16)
    out = np.concatenate(parts, 2).astype("f")
    assert np.isfinite(out).all() and out.shape[2] == 96
    return out.clip(-8, 8)


def samples(path, rows):
    xs = []
    for i in range(0, len(rows), 48):
        block = []
        for r in rows[i : i + 48]:
            with np.load(path / "raw" / (r["key"] + ".npz")) as f:
                block.append(f["x"])
        xs.append(spatial(np.stack(block)))
    return np.concatenate(xs)


def history(k):
    path = OLD / str(k)
    rr = read(path / "registros.json")
    rows = [r for r in rr if r["idx"] is not None]
    assert all(r["idx"] == i for i, r in enumerate(rows))
    X = samples(path, rows)
    with np.load(path / "referencia.npz") as f:
        truth = dict(zip(f["keys"], f["d"], strict=True))
    y = []
    slots = {(r["seed"], r["slot"]): i for i, r in enumerate(rows)}
    for r in rows:
        # Paired no-deficit video and undisturbed control used only for supervision.
        s = r["slot"]
        seed = r["seed"]
        i = r["idx"]
        blank = slots.get((seed, 4))
        clean = slots.get((seed, 3 if s in [8, 9] else s))
        good = (
            blank is not None
            and clean is not None
            and max(abs(rows[j]["onset"] - r["onset"]) for j in [blank, clean]) <= 0.12
        )
        contrast = X[clean, :, 79] - X[blank, :, 79] if good else np.zeros(38)
        y.append(
            [
                float(bool(r["T"])),
                (r["T"] + r["start"] - r["onset"] if r["T"] else -1),
                [0, 1, 0, 1, 2, 3, 0, 0, 4, 5][s],
                *truth[r["key"]],
                *contrast,
                float(good),
            ]
        )
    return X, np.asarray(y, "f"), {r["seed"] for r in rows}


def bank(k):
    out = {}
    card = {}
    seen = set()
    for g, nums in [("entrena", [84, 85, 86, 87]), ("verifica", [88])]:
        x, y, h = zip(*(history(j) for j in nums))
        x = np.concatenate(x)
        y = np.concatenate(y)
        hands = set.union(*h)
        assert len(hands) == sum(map(len, h)) and seen.isdisjoint(hands)
        seen.update(hands)
        assert np.isfinite(y).all()
        out[g + "_x"] = x
        out[g + "_label"] = y
        card[g] = dict(
            profiles=len(y),
            hands=len(hands),
            cross=int(y[:, 0].sum()),
            counter=int(y[:, -1].sum()),
            sets=nums,
        )
    assert seen.isdisjoint({r["seed"] for r in read(OLD / "89/registros.json")})
    dest = CACHE / str(k) / f"banco{k}.npz"
    np.savez_compressed(dest, **out)
    card.update(shape=list(x.shape[1:]), labels=y.shape[1], sha=sha(dest))
    write(ROOT / f"r{k}/Banco.json", card)
    print(card)


if __name__ == "__main__":
    bank(90)
