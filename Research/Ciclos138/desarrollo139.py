"""Bancos disjuntos por mano. No se carga el examen 143."""

import numpy as np
from bancos138 import PAST, folder, load_np


def stack(name):
    rows = [load_np(folder(k) / (name + ".npz")) for k in PAST]
    if name == "old":
        folds = {}
        for j, row in enumerate(rows):
            row["batch"] = np.full(len(row["t"]), j)
            group = j if j < 18 else 18 + (j - 18) // 3
            row["fold"] = np.full(len(row["t"]), group % 6)
            for seed in row["hand"]:
                assert folds.setdefault(seed, group) == group
    result = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    if name == "old":
        assert len(np.unique(result["ids"])) == len(result["ids"])
    return result


def summary(data, mask, dates=None):
    t = data["t"]

    def sub(sel):
        ok = sel & data["ok"] & mask
        fp = sel & ~data["ok"] & mask
        out = dict(
            total=int((sel & data["ok"]).sum()),
            valid=int(ok.sum()),
            fp=int(fp.sum()),
            new=int(
                (
                    fp
                    & ~(
                        data["prior"]
                        & data["original"]
                        & data["previous"]
                        & data["anchor"]
                    )
                ).sum()
            ),
        )
        if dates is not None:
            e = dates[ok] - t[ok]
            out.update(
                hit=int((abs(e) < 0.5).sum()),
                large=int((abs(e) >= 1).sum()),
                mae=float(abs(e).mean()) if len(e) else None,
                bias=float(e.mean()) if len(e) else None,
            )
        return out

    slow = (t >= 6) & (t < 8)
    return dict(
        all=sub(np.ones(len(t), bool)),
        slow=sub(slow),
        recent=sub(data["batch"] >= 18),
        recentSlow=sub((data["batch"] >= 18) & slow),
    )


if __name__ == "__main__":
    data = stack("old")
    for a in ["original", "anchor", "prior", "previous"]:
        print(a, summary(data, data[a]))
    for a in ["prior", "anchor", "previous"]:
        z = data[a] & ~data["ok"]
        print(
            a,
            [
                (k, data[k][z].round(3).tolist()[:12])
                for k in ["consensus", "support", "active"]
            ],
        )
