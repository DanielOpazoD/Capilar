"""Ventanas espaciales que usan observaciones visibles y diferencias con soporte común."""

from hashlib import sha256
import json
import numpy as np
from rutas514 import HERE, WORK


def feature(x):
    if x.ndim != 3 or x.shape[1:] != (19, 372) or not np.isfinite(x).all():
        raise ValueError("Señales incompatibles")
    a = x[:, :, 248:364].reshape(len(x), 19, 29, 4)
    valid = a[..., 3:] > 0.5
    r, g, b, _ = np.moveaxis(a, -1, 0)
    clr = np.stack([g - r, g - b, g, (r + b + g) / 3], axis=-1)

    def mean(y, m):
        return (y * m).sum(2) / np.maximum(1, m.sum(2)).astype("f")

    def regions(y, mask):
        ref = mean(y[:, :, 25:], mask[:, :, 25:])
        views = []
        ix = np.arange(25).reshape(5, 5)
        for group in (ix[1:4, 1:4], ix[:2], ix[3:], ix[:, :2], ix[:, 3:]):
            z = group.ravel()
            ok = mask[:, :, z]
            views.append(
                (mean(y[:, :, z], ok) - ref) * ok.any(2) * mask[:, :, 25:].any(2)
            )
        return np.concatenate(views, axis=2), ref

    zones, base = regions(clr, valid)
    delta, _ = regions(clr - np.roll(clr, 1, axis=1), valid & np.roll(valid, 1, axis=1))
    delta[:, 0] = 0
    mask = valid[:, :, :25]
    y = clr[:, :, :25]
    std = np.sqrt(mean((y - mean(y, mask)[:, :, None]) ** 2, mask))
    raw = x.copy()
    raw[:, :, 248:364] = np.where(valid, a, 0).reshape(len(x), 19, 116)
    return np.concatenate((raw, zones, delta, base, std), axis=-1).astype("f")


def export():
    src = WORK.parent / "ciclos486/nube/banco489.npz"
    card = json.loads((HERE.parent / "Ciclos486/nube/matrices.json").read_text())
    assert sha256(src.read_bytes()).hexdigest() == card["input"]
    with np.load(src, allow_pickle=False) as z:
        arrays = {k: [z[k]] for k in z.files}
    seeds = card["seeds"]
    for num in (486, 492):
        w = WORK.parent / f"ciclos{num}"
        for tag in ("desarrollo", "examen", "replica", "extra"):
            rows = json.loads((w / f"lector{tag}.json").read_text())
            with np.load(w / f"signals{tag}.npz", allow_pickle=False) as z:
                x = z["x"]
            assert len(rows) == len(x)
            for i in range(0, len(rows), 9):
                seed = rows[i]["seed"]
                group = "verifica" if (seed % 1000 - 1) % 6 == 0 else "entrena"
                labels = []
                meta = json.loads((w / f"banco/meta/{seed}.json").read_text())
                for a, b in zip(rows[i : i + 9], meta, strict=True):
                    assert all(
                        a[k] == b[k]
                        for k in ["key", "T", "sha", "case", "crf", "start", "seed"]
                    )
                    offset = (a["origin"] - a["start"]) if a["valid"] else 0
                    curves = np.interp(
                        (0.5 + np.arange(38) * 0.25 + offset) * 30,
                        np.arange(301),
                        b["recovery"] or [0.0] * 301,
                    )
                    labels.append(
                        [
                            b["T"] or 0,
                            int(b["case"] == "detenida"),
                            int(a["valid"]),
                            seed % 4,
                            *curves,
                        ]
                    )
                seeds[group].append(seed)
                arrays[group + "_x"].append(x[i : i + 9])
                arrays[group + "_label"].append(np.array(labels, dtype="f"))
    ids = sum(seeds.values(), [])
    assert len(ids) == len(set(ids)) and max(ids) < 31049000
    out = {}
    for k, v in arrays.items():
        u = np.concatenate(v)
        out[k] = (
            np.concatenate([feature(u[i : i + 90]) for i in range(0, len(u), 90)])
            if k.endswith("_x")
            else u
        )
    for g in ("entrena", "verifica"):
        y = out[g + "_label"].reshape(-1, 9, 42)
        assert len(y) == len(seeds[g]) and np.all(y[:, :, 3] == y[:, :1, 3])
        assert (
            (y[:, :3, 0] > 0).all()
            and (y[:, 3:, 0] == 0).all()
            and (y[:, 3:6, 1] == 1).all()
        )
    dest = WORK / "nube/banco512.npz"
    np.savez_compressed(dest, **out)
    info = dict(
        n=len(out["entrena_x"]),
        v=len(out["verifica_x"]),
        seeds=seeds,
        previous=card["input"],
        input=sha256(dest.read_bytes()).hexdigest(),
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in out.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(info, indent=2) + "\n")
    print(info["n"], info["v"], len(ids), info["input"])


if __name__ == "__main__":
    export()
