"""Crear matrices disjuntas por mano, con supervisión de color solo al entrenar."""

from campo96 import CACHE, ROOT, path, read, write, sha, profiles, truth
import numpy as np
import sys


def part(k):
    rr, x, _, _ = profiles(k)
    rows = [r for r in rr if r["idx"] is not None]
    return rows, x


def make(keys):
    records = []
    xs = []
    latent = []
    colors = []
    for k in keys:
        rows, x = part(k)
        d, c = truth(k, rows)
        records.extend(rows)
        xs.append(x)
        latent.append(d)
        colors.append(c)
    x = np.concatenate(xs)
    keep = np.ones(len(x), bool)
    found = {}
    for i, row in enumerate(x):
        raw = row.tobytes()
        if raw in found and bool(records[found[raw]]["T"]) != bool(records[i]["T"]):
            keep[found[raw]] = keep[i] = False
        found[raw] = i
    rows = [r for i, r in enumerate(records) if keep[i]]
    ids = {(r["seed"], r["slot"]): i for i, r in enumerate(rows)}
    assert len(rows) == len(ids)
    y = []
    for i, r in enumerate(rows):
        s = r["slot"]
        seed = r["seed"]
        sym = 4200001 <= seed <= 4200096
        clean = s % 2 if sym else {8: 3, 9: 3}.get(s, s)
        rival = s ^ 1 if sym else [1, 0, 3, 2, 4, 5, 1, 3, 2, 2][s]

        def link(j):
            v = ids.get((seed, j), i)
            return v if abs(rows[v]["onset"] - r["onset"]) < 0.12 else i

        a = link(clean)
        b = link(rival)
        assert bool(rows[a]["T"]) == bool(r["T"])
        category = s % 2 if sym else [0, 1, 0, 1, 2, 3, 0, 0, 4, 5][s]
        assert (category == 0) == bool(r["T"])
        y.append(
            [
                float(bool(r["T"])),
                r["T"] + r["start"] - r["onset"] if r["T"] else -1.0,
                category,
                a,
                b,
                s // 2 if sym else -1,
            ]
        )
    y = np.column_stack(
        [
            np.asarray(y),
            np.concatenate(latent)[keep],
            np.concatenate(colors)[keep].reshape(len(y), -1),
        ]
    ).astype("f")
    return x[keep], y, {r["seed"] for r in rows}, int((~keep).sum())


def build(k, train):
    arrays = {}
    card = {}
    seen = set()
    for g, keys in [("entrena", train), ("verifica", [88])]:
        x, y, h, excluded = make(keys)
        assert (
            not seen & h and np.isfinite(y).all() and x.dtype == y.dtype == np.float32
        )
        seen.update(h)
        arrays[g + "_x"] = x
        arrays[g + "_label"] = y
        card[g] = dict(
            profiles=len(y),
            hands=len(h),
            sets=keys,
            cross=int(y[:, 0].sum()),
            conflicts=excluded,
            targets={str(j): sha(CACHE / "luz" / f"{j}.npz") for j in keys},
        )
    for j in [93, 94, 95]:
        assert not seen & {r["seed"] for r in read(path(j) / "registros.json")}
    file = CACHE / str(k) / f"banco{k}.npz"
    np.savez_compressed(file, **arrays)
    card.update(sha=sha(file), labels=y.shape[1], shape=list(x.shape[1:]))
    write(ROOT / f"r{k}/Banco.json", card)
    print(
        k,
        card["entrena"]["profiles"],
        card["verifica"]["profiles"],
        card["shape"],
        card["labels"],
        card["sha"],
    )


if __name__ == "__main__":
    if sys.argv[1] == "cache":
        for j in [84, 85, 86, 87, 88, "simetrico", 93, 94, 95, 89, 90, 91, 92]:
            print(j, part(j)[1].shape, flush=True)
    else:
        build(
            int(sys.argv[1]),
            [84, 85, 86, 87, "simetrico"]
            + ([89, 90, 91, 92] if "ampliar" in sys.argv else []),
        )
