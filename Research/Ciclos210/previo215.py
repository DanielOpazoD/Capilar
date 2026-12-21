"""Registro y relojes históricos independientes del ajuste de la nueva política."""

import numpy as np
import torch
from datos192 import BUILD, A, read
W = BUILD / "ciclos210"
from datos180 import baseline, views
from atlas181 import detail
from mascara181 import clean
from inferencia174 import infer as prior, neural
from inferir183 import infer as nn183, add
from reloj178 import clocks
import fisica176


def prepare(folder):
    folder = W / "banco" / folder
    rr = [r for r in read(folder / "Lecturas.json") if r["idx"] is not None]
    assert all(i == r["idx"] for i, r in enumerate(rr))
    keys = [r["key"] for r in rr]
    x = np.load(folder / "x.npy")
    assert len(x) == len(rr)
    x[:, :, :178] = 0
    a = baseline(*clocks(rr), prior(x))
    robust = []
    dense = []
    for start in range(0, len(rr), 48):
        raw = []
        for key in keys[start : start + 48]:
            with np.load(folder / "raw" / (key + ".npz")) as f:
                raw.append(f["x"])
        batch = np.stack(raw)
        robust.append(clean(batch))
        dense.append(detail(batch))
    xr = np.concatenate(robust)
    a["clean"] = 0.5 * (neural(xr)["n"][:, -1] + fisica176.infer(xr)[:, -1])
    dense = np.concatenate(dense)
    a["signal"] = views(dense)
    add(a, nn183(dense))
    np.savez(W / f"previo{folder.name}.npz", keys=keys, atlas=dense, **a)
    print(folder.name, len(rr), flush=True)


def paired():
    import hashlib

    root = A / "contraste"
    rows = read(root / "Manifiesto.json")
    x = []
    raw = []
    h = []
    g = []
    keys = []
    starts = []
    for r in rows:
        path = root / "reto/clips" / (r["key"] + ".mp4")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == r["sha"]
        with np.load(root / "registro" / (r["key"] + ".npz")) as f:
            assert f["digest"].item() == r["sha"]
            if f["reason"].item() != "ok":
                continue
            for name, seq in zip(
                ["x", "raw", "h", "g", "onset"], [x, raw, h, g, starts]
            ):
                seq.append(f[name])
            keys.append(r["key"])
    np.savez(W / "pairs.npz", x=x, raw=raw, h=h, g=g, starts=starts, keys=keys)
    print("pares", len(keys), flush=True)


if __name__ == "__main__":
    import time

    torch.set_num_threads(1)
    paired()
    pending = set(["deriva", "estres", "173"])
    end = time.monotonic() + 7200
    while pending:
        if time.monotonic() > end:
            raise TimeoutError(pending)
        for name in sorted(pending):
            if (W / "banco" / name / "Lecturas.json").exists():
                prepare(name)
                pending.remove(name)
        if pending:
            time.sleep(3)
