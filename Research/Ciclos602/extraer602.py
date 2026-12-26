"""Extracción por toma y relojes de referencia, sin acceso al grupo ni al diagnóstico."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from banco596 import spatial

from datos602 import WORK
from huella602 import huella


def capture(z, q, pos):
    if not (np.isfinite(z).all() and np.isfinite(q).all()):
        return np.zeros((101, 64), "f")
    if not np.isfinite(pos).all():
        pos = np.full_like(pos, np.nan)
    return np.column_stack((spatial(z, q, pos), huella(z, q, pos)))


def signals(path):
    with np.load(path) as f:
        z, q, p = f["z"], f["q"], f["pos"]
    out = np.stack(
        [
            capture(a.astype(float), b.astype(float), c.astype(float))
            for a, b, c in zip(z, q, p, strict=True)
        ]
    )
    assert np.isfinite(out).all()
    np.save(path.with_name("signal" + path.stem[3:] + ".npy"), out)
    return len(z)


def fromswift(name, folder):
    root = folder / name
    dest = WORK / name
    dest.mkdir(exist_ok=True)
    rows = json.loads((root / "plan600.json").read_text())
    with np.load(root / "senales600.npz") as f:
        np.savez(
            dest / "raw00000.npz",
            z=f["z"].astype("f"),
            q=f["q"].astype("f"),
            pos=f["position"].astype("f"),
        )
    (WORK / (name + ".json")).write_text(json.dumps(rows, allow_nan=False))


def original(x):
    from confianza601 import passive
    from decision598 import combine, criterion, evidence, measure
    from fisica598 import optics
    from inferir597 import ensembles

    p = combine(ensembles(x), criterion()["grupo"])
    q = optics(x)
    f, d, valid, _ = passive(p, q)
    e = evidence(p, q)
    _, s, base = measure(e, criterion())
    f = np.column_stack(
        [
            f,
            base,
            q["rgb_m"],
            q["m"],
            q["s"],
            q["rgb_s"],
            q["rgb_l"],
            q["trust"],
            q["g_s"],
            q["G"],
            q["noise"],
            q["a"],
        ]
    )
    return {
        "f": np.nan_to_num(f).clip(-50, 50).astype("f"),
        "net": e["net"],
        "score": s,
        "base": base,
        "c600": d,
        "valid": valid,
        "err": e["err"],
    }


def frozen(path):
    x = np.load(path.with_name("signal" + path.stem[3:] + ".npy"))[:, :, :32].copy()
    data = original(x)
    with np.load(path) as f:
        if "light" in f:
            from maestro597 import teach

            teacher = teach(f["light"], f["bright"])
            data["c588b"] = np.where(teacher[:, 102] > 0, teacher[:, 103], np.nan)
        if "c588b" in f:
            data["c588b"] = f["c588b"]
    np.savez(path.with_name("ref" + path.stem[3:] + ".npz"), **data)


def paths(name):
    return sorted((WORK / name).glob("raw*.npz"))


if __name__ == "__main__":
    mode = sys.argv[1]
    for name in sys.argv[2:]:
        if mode == "signals" and name in ("swift", "swiftB", "piloto"):
            fromswift(
                name, WORK if name in ("swift", "swiftB") else WORK.parent / "ciclos596"
            )
        files = paths(name)
        assert files
        if mode == "signals":
            with ProcessPoolExecutor(6) as pool:
                print(name, sum(pool.map(signals, files)), flush=True)
        elif mode == "frozen":
            for path in files:
                frozen(path)
                if path == files[0]:
                    print(name, "inicio", flush=True)
            print(name, "listo", flush=True)
        else:
            raise ValueError(mode)
