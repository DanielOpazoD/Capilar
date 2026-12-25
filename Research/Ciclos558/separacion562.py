"""Comparar el orden de los gemelos y entre manos para aislar la pérdida de discriminación."""

import json

import numpy as np

from paneles558 import HERE


def run():
    panels = []
    for file in ["Examen562.npz", "ExamenR562.npz"]:
        with np.load(HERE / file, allow_pickle=False) as f:
            panels.append(
                {
                    k: f[k][f["cut"] == 8]
                    for k in (
                        "y",
                        "seed",
                        "case",
                        "crf",
                        "visible",
                        "confirmation",
                        "estimate",
                        "score",
                        "group",
                    )
                }
            )
    d = {k: np.concatenate([p[k] for p in panels]) for k in panels[0]}
    out = {}
    for crf in [0, 18, 28]:
        i = np.flatnonzero(d["visible"] & (d["y"] >= 6) & (d["crf"] == crf))
        j = i + 3
        assert len(i) == 100 and len(np.unique(d["seed"][i])) == len(i)
        assert (
            np.array_equal(d["seed"][i], d["seed"][j])
            and (d["case"][j] == "detenida").all()
            and (d["crf"][j] == crf).all()
        )
        other = ~np.eye(len(i), dtype=bool)

        def measure(name):
            a = d[name][i]
            b = d[name][j]
            diff = a[:, None] - b[None, :]
            rank = (diff > 1e-5) + 0.5 * (abs(diff) <= 1e-5)
            return dict(
                pares=len(i),
                mayor=int((diff.diagonal() > 1e-5).sum()),
                empate=int((abs(diff.diagonal()) <= 1e-5).sum()),
                menor=int((diff.diagonal() < -1e-5).sum()),
                ordenEntreManos=float(rank[other].mean()),
                ordenEntreManosMismaSerie=float(
                    rank[other & (d["group"][i, None] == d["group"][None, j])].mean()
                ),
            )

        e = abs(d["estimate"][i] - d["y"][i])
        out[crf] = dict(
            local=measure("confirmation"),
            final=measure("score"),
            maeInterno=float(e.mean()),
            dentro=int((e < 0.5).sum()),
        )
    (HERE / "Separacion562.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(out)


if __name__ == "__main__":
    run()
