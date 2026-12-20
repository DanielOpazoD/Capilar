"""Agrega al color los observables del lector 83 y rivales de la misma mano."""

import numpy as np
from evidencia90 import read, write, sha, CACHE, ROOT, OLD
from bancoPares import bank


def capture():
    import datos
    from unittest.mock import patch
    import torch

    torch.set_num_threads(3)
    with (
        patch.object(datos, "CACHE", CACHE),
        patch.object(
            datos, "read", lambda f: {"simetrico": {"reto": range(4200001, 4200097)}}
        ),
    ):
        datos.baseline("simetrico")


def create(k, extra=False):
    bank(k, extra)
    path = ROOT / f"r{k}/Banco.json"
    card = read(path)
    dest = CACHE / str(k) / f"banco{k}.npz"
    with np.load(dest) as f:
        out = dict(f)
    for g in ("entrena", "verifica"):
        rows = []
        xx = []
        for j in card[g]["sets"] + (["simetrico"] if g == "entrena" and extra else []):
            folder = CACHE / j if isinstance(j, str) else OLD / str(j)
            rr = [r for r in read(folder / "registros.json") if r["idx"] is not None]
            assert all(i == r["idx"] for i, r in enumerate(rr))
            if j == "simetrico":
                assert [(r["seed"], r["slot"]) for r in rr] == sorted(
                    (r["seed"], r["slot"]) for r in rr
                )
            rows.extend(rr)
            with np.load(folder / "perfiles.npz") as f:
                xx.append(f["x"])
        x = out[g + "_x"]
        y = out[g + "_label"]
        ids = {(r["seed"], r["slot"]): i for i, r in enumerate(rows)}
        assert len(ids) == len(rows) == len(x)
        links = []
        for i, r in enumerate(rows):
            j = r["slot"]
            assert bool(r["T"]) == bool(y[i, 0])
            s = j ^ 1 if y[i, 83] else [1, 0, 3, 2, 4, 5, 1, 3, 2, 2][j]
            other = ids.get((r["seed"], s), i)
            links.append(
                [
                    other,
                    int(
                        y[i, 0] != y[other, 0]
                        and abs(r["onset"] - rows[other]["onset"]) <= 0.12
                    ),
                ]
            )
        out[g + "_x"] = np.concatenate([x, np.concatenate(xx)], 2)
        out[g + "_label"] = np.column_stack([y, np.array(links, "f")])
        card[g]["rivals"] = int(out[g + "_label"][:, -1].sum())
    assert all(np.isfinite(v).all() and v.dtype == np.float32 for v in out.values())
    np.savez_compressed(dest, **out)
    card.update(shape=[38, 133], labels=86, sha=sha(dest))
    write(path, card)
    print(card)


if __name__ == "__main__":
    import sys

    if sys.argv[1] == "capture":
        capture()
    else:
        create(int(sys.argv[1]), "extra" in sys.argv)
