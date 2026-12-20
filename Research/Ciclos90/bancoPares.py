"""Pares de entrenamiento. Los índices de pareja solo se entregan a la función de pérdida."""

import numpy as np
from evidencia90 import read, write, sha, CACHE, ROOT, OLD, samples


def pairs(rows, xx, yy, symmetric):
    ids = {(r["seed"], r["slot"]): i for i, r in enumerate(rows)}
    assert len(ids) == len(rows) == len(xx) == len(yy)
    links = []
    for i, r in enumerate(rows):
        s = r["slot"]
        clean = s % 2 if symmetric else {8: 3, 9: 3, 6: 0, 7: 2}.get(s, s)
        j = ids.get((r["seed"], clean), i)
        if abs(rows[j]["onset"] - r["onset"]) > 0.12:
            j = i
        assert yy[i, 0] == yy[j, 0]
        kind = s // 2 if symmetric else {8: 1, 9: 1, 6: 4, 7: 4}.get(s, 0)
        links.append([j, kind, int(j != i), int(symmetric)])
    return np.column_stack((yy, np.array(links, "f")))


def extended():
    path = CACHE / "simetrico"
    assert read(path / "ready.json")["hands"] == 96
    records = []
    for seed in range(4200001, 4200097):
        for r in read(path / f"reto/{seed}.json"):
            with np.load(path / "raw" / (r["key"] + ".npz")) as f:
                assert r["sha"] == f["digest"].item()
                if f["x"].size:
                    records.append(dict(r, slot=r["index82"], onset=float(f["start"])))
    x = samples(path, records)
    with np.load(path / "referencia.npz") as f:
        truth = dict(zip(f["keys"], f["d"], strict=True))
    y = []
    for r in records:
        t = r["T"]
        y.append(
            [
                float(bool(t)),
                t + r["start"] - r["onset"] if t else -1.0,
                0 if t else 1,
                *truth[r["key"]],
                *np.zeros(39),
            ]
        )
    return x, pairs(records, x, np.array(y, "f"), True)


def bank(k, extra=False):
    base = CACHE / "90/banco90.npz"
    card = read(ROOT / "r90/Banco.json")
    assert card["sha"] == sha(base)
    with np.load(base) as f:
        out = dict(f)
    for group in ("entrena", "verifica"):
        rows = [
            r
            for j in card[group]["sets"]
            for r in read(OLD / str(j) / "registros.json")
            if r["idx"] is not None
        ]
        x, y = out[group + "_x"], out[group + "_label"]
        y = pairs(rows, x, y, False)
        if group == "entrena" and extra:
            new, z = extended()
            z[:, 80] += len(x)
            x = np.concatenate([x, new])
            y = np.concatenate([y, z])
            card[group].update(
                profiles=len(y),
                hands=191 + 96,
                cross=int(y[:, 0].sum()),
                additional=len(z),
                seeds=[4200001, 4200096],
            )
        card[group]["links"] = int(y[:, 82].sum())
        out[group + "_x"] = x
        out[group + "_label"] = y
    assert all(np.isfinite(v).all() and v.dtype == np.float32 for v in out.values())
    dest = CACHE / str(k) / f"banco{k}.npz"
    np.savez_compressed(dest, **out)
    card.update(labels=y.shape[1], sha=sha(dest))
    write(ROOT / f"r{k}/Banco.json", card)
    print(card)


if __name__ == "__main__":
    import sys

    bank(int(sys.argv[1]), "extra" in sys.argv)
