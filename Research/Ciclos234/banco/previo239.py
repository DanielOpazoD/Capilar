"""Registro y relojes históricos independientes del ajuste de la nueva política."""

import fisica176
import numpy as np
import torch
from atlas181 import detail
from datos180 import baseline, views
from datos192 import BUILD, read
from inferencia174 import infer as prior
from inferencia174 import neural
from inferir183 import add
from inferir183 import infer as nn183
from mascara181 import clean
from reloj178 import clocks

W = BUILD / "ciclos234"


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
    temp = folder / "previo.tmp.npz"
    target = W / f"previo{folder.name}.npz"
    np.savez(temp, keys=keys, atlas=dense, **a)
    if target.exists():
        # Idempotencia sin reemplazar las matrices ya publicadas.
        from hashlib import sha256

        assert (
            sha256(target.read_bytes()).digest() == sha256(temp.read_bytes()).digest()
        )
        temp.unlink()
    else:
        temp.replace(target)
    print(folder.name, len(rr), flush=True)


if __name__ == "__main__":
    assert __debug__
    import time

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    pending = {"deriva", "estres", "173"}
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
